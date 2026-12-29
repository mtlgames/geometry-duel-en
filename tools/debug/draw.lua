-- Use after warp.lua with emu.py --debugger. Log distinct text uploads.
local mem = PCSX.getMemPtr()
local function word(a)
  local i = a % 0x200000
  return mem[i] + 256 * mem[i+1]
end
local seen = {}
local overlay_now
local function setword(a, v)
  for i = 0, 3 do
    mem[(a+i)%0x200000] = v%256
    v = math.floor(v/256)
  end
end
local function write(a, text)
  for i = 1, #text do mem[(a+i-1)%0x200000] = text:byte(i) end
  mem[(a+#text)%0x200000] = 0
end

-- Optional marker-only stress fixtures. Each runs inside its own overlay.
local function hook(overlay, pc, fn)
  L.on_exec(pc, function()
    if word(0x6bfc0) == overlay then fn(PCSX.getRegisters().GPR.n) end
  end)
end
if STRESS then
  hook(2, 0x800d464c, function(r)
    setword(r.sp+0x16f8, 3)
    mem[(r.sp+0xd72)%0x200000] = 0
  end)
  hook(2, 0x800d1d88, function(r)
    setword(r.s8+0x463e, 0x00010001)
    r.s4 = 0
  end)
  hook(2, 0x800d0260, function(r)
    setword(r.s0, 1)
    setword(r.s0+8, 0x80011c00)  -- unused end of the string pool (the card commentaries on the original disc)
    write(0x11c02, assert(MAIL))
  end)
  hook(3, 0x800d8544, function(r)
    if L.frame > 1200 then setword(0xc1dcc, 0) end
  end)
end
-- Point the SELECT help table at resident strings with no known visible
-- consumer. The engine reads at most 40 bytes per row, so six consecutive
-- pointers can display the full 20 x 6 text from the unused card panel.
if PREVIEW then
  local targets = {0x6c99c, 0x6c9fe, 0x6ca30, 0x6ca45, 0x6ca5a, 0x6ca6f, 0x6ca84, 0x6cad8}
  if PREVIEW == 1 then
    for i=1,6 do targets[i] = 0x108bc + (i-1)*40 end
    targets[7], targets[8] = 0x19bcc, 0x6c697
  end
  hook(3, 0x800d1238, function()
    for i, addr in ipairs(targets) do setword(0x74b98 + 4*i, 0x80000000 + addr) end
  end)
end
L.on_exec(0x8001c0f0, function()
  local r = PCSX.getRegisters().GPR.n
  if RULER and r.ra%0x200000 == 0x20628 then
    write(0x21e80, string.rep("[fj] The quick browW", 6))
    r.a0 = 0x80021e80
  end
  local ptr = r.a0 % 0x200000
  local raw = ""
  for i = ptr, ptr + 39 do
    if mem[i] == 0 then break end
    raw = raw .. string.format("%02x", mem[i])
  end
  local key = string.format("%05x %05x %dx%d %d,%d %s", (r.ra-8)%0x200000, ptr,
      word(r.sp+28), word(r.sp+32), r.a1%65536, r.a2%65536, raw)
  if word(0x6bfc0) ~= overlay_now then
    overlay_now = word(0x6bfc0)
    L.log("OVL " .. overlay_now)  -- tools/tour.py: which overlay the next lines' addresses belong to
  end
  if not seen[overlay_now .. key] then
    L.log("DRAW " .. L.frame .. " " .. key)
    seen[overlay_now .. key] = true
  end
end)
