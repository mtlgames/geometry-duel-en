-- Play whole DPK scripts through the game's own runner: every record in file order, names substituted, choices open.
-- One cold boot plays a list of scripts from the disc and shoots each record once its text is complete.
--
--   python -X utf8 tools/skill.py emu.py build/geometry_duel_en.cue --out work/qa/x --debugger \
--     --script tools/debug/play_dpk.lua --var "LIST='01001S,TU_810'" --frames 20000
--
-- Optional: HERO, NAVI (Shift-JIS bytes), ONLY='3,7' (records to shoot).
-- tools/tour.py drives this for all 332 scripts. Logs "REC <script> <record> <frame>" per shot, "PLAY_DONE" at the end.
-- A record normally names its successor (+0xd5, one byte per choice) and a choice count of -1 ends the script; both
-- are rewritten after the load so that no branch is skipped.

local mem = PCSX.getMemPtr()
local function peek(a) return mem[a % 0x200000] end
local function poke(a, v) mem[a % 0x200000] = v % 256 end
local function peek16(a) return peek(a) + 256 * peek(a + 1) end
local function peek32(a) return peek16(a) + 65536 * peek16(a + 2) end
local function pokestr(a, s)
  for i = 1, #s do poke(a + i - 1, s:byte(i)) end
  poke(a + #s, 0)
end

local CUR_OVL, DPK_NAME, DPK_FLAG, TRIGGERS = 0x8006BFC0, 0x800BAF47, 0x800BAF56, 0x800C29A8
local BUF, HEAD, SIZE = 0x800E2640, 36, 314
local scripts = {}
for name in LIST:gmatch("[^,]+") do scripts[#scripts + 1] = name end
local only
if ONLY then
  only = {}
  for n in tostring(ONLY):gmatch("%d+") do only[tonumber(n)] = true end
end

local at, me, playing = 0, nil, false
local counts, done, since, ready = {}, nil, 0, 0

local warped = false
L.on_exec(0x8001B640, function()
  if warped then return end
  warped = true
  PCSX.getRegisters().GPR.n.s0 = 2
end)
L.on_exec(0x800C8260, function()
  if peek32(CUR_OVL) ~= 2 then return end
  local n = peek32(TRIGGERS)
  if n > 0 and n < 32 then
    for i = 0, n - 1 do poke(TRIGGERS + 0x17 + i * 0x14, 1) end
  end
end)
-- Mode switch: run the next script (mode 1) whatever the last one asked for.
L.on_exec(0x800C82DC, function()
  if peek32(CUR_OVL) ~= 2 then return end
  playing = false
  at = at + 1
  if at > #scripts then
    L.log("PLAY_DONE " .. #scripts .. " scripts, frame " .. L.frame)
    L.stop()
    return
  end
  if HERO then pokestr(0x800BF24C, HERO) end
  if NAVI then pokestr(0x800BF266, NAVI) end
  pokestr(DPK_NAME, scripts[at])
  poke(DPK_FLAG, 0)
  PCSX.getRegisters().GPR.n.s1 = 1
end)
-- The script is loaded; the names are substituted next.
L.on_exec(0x800C9130, function()
  if peek32(CUR_OVL) ~= 2 then return end
  local r = PCSX.getRegisters().GPR.n
  me = r.s1 % 0x200000
  local n = peek32(me + 0x8bc)
  counts = {}
  for i = 0, n - 1 do
    local rec = BUF + HEAD + i * SIZE
    local c = peek16(rec + 2)
    counts[i] = (c == 0xFFFF) and 0 or c
    local last = i == n - 1
    if last then
      poke(rec + 2, 0xFF)
      poke(rec + 3, 0xFF)
    else
      if c == 0xFFFF then
        poke(rec + 2, 0)
        poke(rec + 3, 0)
      end
      for k = 0, 2 do poke(rec + 0xd5 + k, i + 1) end
    end
  end
  counts.n = n
  L.log(string.format("SCRIPT %s records %d frame %d", scripts[at], n, L.frame))
  playing, done, since, ready = true, nil, 0, 0
end)

-- Next-record loader: without a duel before it the result at +0x9e8 is -1, and a script that branches on it loops.
L.on_exec(0x800C9994, function()
  if playing and peek32(CUR_OVL) == 2 then
    for i = 0, 3 do poke(me + 0x9e8 + i, 0) end
  end
end)

L.on_frame(function(n)
  if not playing or peek32(CUR_OVL) ~= 2 then return end
  local rec = peek32(me + 0x8c4)
  if rec >= counts.n then return end
  local text = BUF + HEAD + rec * SIZE + 4
  since = since + 1
  if rec ~= done then
    if peek(me + 0x695) >= 4 or peek(text) == 0 then
      ready = ready + 1
    else
      ready = 0
      if since % 12 == 0 then
        L.press("circle", 3)
        L.press("-", 5)
      end
    end
    -- choices open a little after the text is complete
    if ready >= ((counts[rec] > 0) and 40 or 10) then
      if peek(text) ~= 0 and (not only or only[rec]) then
        L.shot(string.format("%s_%03d.png", scripts[at], rec))
        L.log(string.format("REC %s %d %d", scripts[at], rec, n))
      end
      done, since, ready = rec, 0, 0
    end
  elseif since % 30 == 3 then
    L.press("circle", 3)
    L.press("-", 5)
  end
end)
