-- In-game String Viewer for Geometry Duel (PS1, SLPS-01575).
-- Boots cold straight into ADV.BIN dialogue box (0x800CC1C8 / 0x8001C0F0), then swaps in
-- any list of string IDs one after another on a single cold boot, completing the typewriter
-- instantly, logging "TEXT <id>" for textcover.py, and saving one screenshot per string.
--
-- Usage (via tools/debug/strview.py or direct emu.py):
--   python -X utf8 tools/skill.py emu.py "rom/Geometry Duel (Japan).cue" --out work/qa/strview \
--     --debugger --script tools/debug/strview.lua --var "LIST='work/qa/strview_list.tsv'" \
--     --frames 4000
--
-- LIST TSV format (UTF-8, tab-separated, no header; '#' comments ignored):
--   id<TAB>speaker_id<TAB>hex_bytes
--   (or if hex_bytes starts with '@0x', passes that RAM address directly as $a1!)
--
-- Alternatively, pass --var "ADDRS='80010000,80010020'" to view resident RAM strings directly.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function peek16(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256
end
local function poke16(a, v)
  local o = a % 0x200000
  v = v % 65536
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256)
end
local function peek32(a)
  local o = a % 0x200000
  return mem[o] + mem[o + 1] * 256 + mem[o + 2] * 65536 + mem[o + 3] * 16777216
end
local function poke32(a, v)
  local o = a % 0x200000
  v = v % 4294967296
  mem[o] = v % 256
  mem[o + 1] = math.floor(v / 256) % 256
  mem[o + 2] = math.floor(v / 65536) % 256
  mem[o + 3] = math.floor(v / 16777216) % 256
end
local function pokestr(a, s)
  for i = 1, #s do poke(a + i - 1, s:byte(i)) end
  poke(a + #s, 0)
end

local function hex_to_bytes(h)
  local t = {}
  for b in h:gmatch("%x%x") do t[#t + 1] = string.char(tonumber(b, 16)) end
  return table.concat(t)
end

-- Load target string list
local items = {}
if LIST and LIST ~= "" then
  local path = (LIST:match("^%a:") or LIST:match("^/")) and LIST or (ROOT .. LIST)
  local f = assert(io.open(path, "r"), "strview.lua: cannot open LIST=" .. tostring(path))
  for line in f:lines() do
    line = line:gsub("\r$", "")
    if line ~= "" and not line:match("^#") then
      local id, spk, payload = line:match("^([^\t]+)\t([^\t]+)\t(.*)$")
      if not id then error("strview.lua: bad TSV line: " .. line) end
      local item = { id = id, spk = tonumber(spk) or 1 }
      if payload:match("^@0[xX]%x+$") then
        item.addr = tonumber(payload:sub(2))
      else
        item.bytes = hex_to_bytes(payload)
      end
      items[#items + 1] = item
    end
  end
  f:close()
elseif ADDRS and ADDRS ~= "" then
  for a in ADDRS:gmatch("[^,]+") do
    local num = tonumber(a, 16) or tonumber(a)
    if num then
      items[#items + 1] = { id = string.format("%08X", num), spk = 1, addr = num }
    end
  end
else
  error("strview.lua: pass --var \"LIST='path.tsv'\" or --var \"ADDRS='80010000,...'\"")
end

if #items == 0 then error("strview.lua: empty string list") end

local ADDR_CUR_OVL  = 0x8006BFC0
local ADDR_DPK_NAME = 0x800BAF47
local ADDR_DPK_FLAG = 0x800BAF56
local ADDR_DPK_BUF  = 0x800E2640
-- Write into record 0's 200-byte text field. The link ID immediately follows.
local SCRATCH_BUF   = 0x800E2668

local warped = false
local adv_dispatched = false
local cur_idx = 0
local box_addr = nil
local wait_frames = 0
local state = "boot" -- boot -> active -> wait_draw -> advance -> done

-- Step 1: Jump straight into ADV.BIN (overlay 2)
L.on_exec(0x8001B640, function()
  if warped then return end
  warped = true
  local regs = PCSX.getRegisters()
  regs.GPR.n.s0 = 2
  L.log("STRVIEW boot -> ADV frame=" .. L.frame .. " items=" .. #items)
end)

-- Step 2: Skip auto-triggers at 0x800C8260 and enter DPK runner cleanly at 0x800C82DC
L.on_exec(0x800C8260, function()
  if adv_dispatched or peek32(ADDR_CUR_OVL) ~= 2 then return end
  local cnt = peek32(0x800C29A8)
  if cnt > 0 and cnt < 32 then
    for i = 0, cnt - 1 do poke(0x800C29A8 + 0x17 + i * 0x14, 1) end
  end
end)
L.on_exec(0x800C82DC, function()
  if adv_dispatched or peek32(ADDR_CUR_OVL) ~= 2 then return end
  adv_dispatched = true
  local regs = PCSX.getRegisters()
  pokestr(ADDR_DPK_NAME, DPK_BG or "01001S")
  poke(ADDR_DPK_FLAG, 0)
  regs.GPR.n.s1 = 1
  L.log("STRVIEW enter DPK runner frame=" .. L.frame)
end)

-- Step 3: Hook ADV.BIN draw_dialog_box(box $a0, str $a1, speaker $a2, out $a3) at 0x800CC1C8
L.on_exec(0x800CC1C8, function()
  if peek32(ADDR_CUR_OVL) ~= 2 then return end
  if state == "done" then return end

  -- Advance only when entering from boot or after finishing the previous shot
  if state == "boot" or state == "advance" then
    cur_idx = cur_idx + 1
  end
  if cur_idx > #items then
    state = "done"
    L.stop()
    return
  end

  local item = items[cur_idx]
  local regs = PCSX.getRegisters()
  box_addr = regs.GPR.n.a0

  -- Patch record 0 of loaded DPK so next_idx loops back to 0 forever and has 0 choices
  poke16(ADDR_DPK_BUF + 0x26, 0)   -- choice_count = 0 (not -1 EOF, not >0 choice)
  poke(ADDR_DPK_BUF + 0xF9, 0)     -- next record = 0

  if item.addr then
    -- Copy NUL-terminated string from RAM into record 0 text buffer
    local i = 0
    while i < 198 do
      local c = peek(item.addr + i)
      poke(SCRATCH_BUF + i, c)
      if c == 0 then break end
      i = i + 1
    end
    poke(SCRATCH_BUF + i, 0)
    poke(SCRATCH_BUF + i + 1, 0)
  else
    local b = item.bytes
    assert(#b <= 198, "viewer text must leave room for two NULs")
    for i = 1, #b do poke(SCRATCH_BUF + i - 1, b:byte(i)) end
    poke(SCRATCH_BUF + #b, 0)
    poke(SCRATCH_BUF + #b + 1, 0)
  end
  regs.GPR.n.a1 = SCRATCH_BUF
  regs.GPR.n.a2 = item.spk

  -- Log in textcover.py's expected format
  if state == "boot" or state == "advance" then
    L.log("TEXT " .. item.id)
  end
  state = "typing"
  wait_frames = 0
end)

L.on_frame(function(n)
  if state == "typing" and box_addr then
    wait_frames = wait_frames + 1
    local min_wait = (cur_idx == 1) and 90 or 12
    -- Tap circle while typing so the game's own 0x800CC694 finishes the typewriter cleanly
    if (cur_idx > 1 and wait_frames == 6) or (wait_frames >= min_wait - 20 and wait_frames % 15 == 0 and peek(box_addr + 0x2E1) < 4) then
      L.press("circle", 4)
      L.press("-", 6)
    end
    if wait_frames >= min_wait and peek(box_addr + 0x2E1) >= 4 then
      state = "shoot"
      wait_frames = 0
    end
  elseif state == "shoot" and box_addr then
    wait_frames = wait_frames + 1
    if wait_frames == 4 then
      local item = items[cur_idx]
      local safe = item.id:gsub("[^%w_%-]", "_")
      L.shot(string.format("s%04d_%s.png", cur_idx, safe))
      if cur_idx >= #items then
        state = "done"
        L.log("STRVIEW_DONE " .. cur_idx .. "/" .. #items .. " frame=" .. n)
        L.stop()
      else
        state = "advance"
        wait_frames = 0
        -- Press circle to advance to next record (loops record 0 -> 0x800CC1C8)
        L.press("circle", 4)
        L.press("-", 6)
      end
    end
  elseif state == "advance" then
    wait_frames = wait_frames + 1
    if wait_frames % 25 == 0 then
      L.press("circle", 4)
      L.press("-", 6)
    end
  end
end)
