-- Load before draw.lua, after warp.lua: show strings and cards the scene would not reach by itself.
--
-- SWAP='addr,addr,..;addr,..' (hex): groups of strings that share a box. Each time the game draws a string of a
--   group, it gets the group's next one, so opening a prompt again and again shows them all in the real box.
--   FIRST=N starts N strings into the group.
--   '!' before an address: only a target, never replaced (a string the scene needs elsewhere).
--   '@' before an address: not a string but a call of the renderer; whatever it draws is replaced.
-- CARDS=1: each time the status panel opens it shows the next of the 281 abilities, on its own card (FIRST too).

local mem = PCSX.getMemPtr()
local function word(a)
  a = a % 0x200000
  return mem[a] + 256 * mem[a + 1]
end

if SWAP then
  local member, site, groups = {}, {}, {}
  for part in SWAP:gmatch("[^;]+") do
    local g = { at = FIRST or 0 }
    groups[#groups + 1] = g
    for mark, hex in part:gmatch("([!@]?)(%x+)") do
      local a = tonumber(hex, 16) % 0x200000
      if mark == "@" then
        site[a] = g
      else
        g[#g + 1] = a
        if mark == "" then member[a] = g end
      end
    end
  end
  L.on_exec(0x8001C0F0, function()
    local r = PCSX.getRegisters().GPR.n
    local g = member[r.a0 % 0x200000] or site[(r.ra - 8) % 0x200000]
    if not g then return end
    g.at = g.at % #g + 1
    r.a0 = 0x80000000 + g[g.at]
    L.log(string.format("SWAP %d %d/%d", L.frame, g.at, #g))
  end)
end

-- HELP=N: the battle help line (FIGHT 0x800D0D68 skips a message that is already up) is drawn anew every N frames.
if HELP then
  L.on_exec(0x800D0D68, function()
    if word(0x6BFC0) == 3 and L.frame > 1240 and L.frame - (help_at or 0) >= HELP then
      help_at = L.frame
      PCSX.getRegisters().GPR.n.v1 = 0x7FFFFFFF
    end
  end)
end

if CARDS then
  local k = FIRST or 0
  local function card(row) return word(0x6DFEC + row * 0x38 + 2) end  -- 0x8006DFEC: one row per ability, by card
  L.on_exec(0x8001F550, function()
    local row, slot = k % 281, 0
    while row - slot > 0 and card(row - slot - 1) == card(row) do slot = slot + 1 end
    local r = PCSX.getRegisters().GPR.n
    r.a0, r.a2 = card(row), slot
    k = k + 1
    L.log(string.format("CARD %d %d %d", k, r.a0, r.a2))
  end)
end
