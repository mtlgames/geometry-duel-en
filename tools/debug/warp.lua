-- Debug warp for Geometry Duel (PS1, SLPS-01575).
-- From a cold boot, hooks main() overlay dispatch (0x8001B640) to jump directly to any
-- overlay, chapter, ADV mode, DPK dialogue/record, fight, or FMV without logos/OP.STR.
--
-- Usage:
--   python -X utf8 tools/skill.py emu.py "rom/Geometry Duel (Japan).cue" --out work/qa/warp \
--     --debugger --script tools/debug/warp.lua --var "SCENE='adv_shop'" --frames 1500 --sheet
--
-- Extra runtime overrides (all optional):
--   --var "DPK='16001S'"      (load any DPK script in ADV.BIN)
--   --var "DPK_REC=11"        (jump to record N inside DPK after record 0)
--   --var "CHAPTER=15"        (0..34 -> TFS010..TFS360)
--   --var "FIGHT=230"         (fight ID from ADV fight table)
--   --var "GOD=1"             (pin player HP in battle / max stats)
--   --var "FAST=1"            (max money/stats)
--   --var "NOENC=1"           (accepted for skill compatibility)
--
-- scene_states.py regen passes SCENE_FLAG / SCENE_VAL (RAM byte proving the scene landed).
-- This logs "SCENE_OK <scene>" / "SCENE_FAIL <scene>" whenever that check flips.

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

-- Key SLPS_015.75 RAM addresses (verified in docs/re/):
local ADDR_CUR_OVL    = 0x8006BFC0  -- u32 current overlay (0..9)
local ADDR_PREV_OVL   = 0x8006BFC4  -- u32 previous overlay
local ADDR_CHAR_PROF  = 0x8006BFCC  -- u32 1 = play 99000t (Character Profiles)
local ADDR_TUTO_MODE  = 0x8006BFD0  -- u32 >0 = Tutorial menu mode
local ADDR_STFROL_SEL = 0x8006BFD4  -- u32 <=0 = STAFF.STR, >0 = TUTO.STR (when prev_ovl==2)
local ADDR_ADV_INIT   = 0x8006BFD8  -- u32 0 = run initial scenario setup in ADV.BIN
local ADDR_SKIP_INTRO = 0x8006BFE0  -- u16 !=0 skips logos + OP.STR in TITLE.BIN
local ADDR_SL_MODE    = 0x8006BFE2  -- u8  0 = Save/Load menu, 1 = Load-only (Title Continue)

local ADDR_ADV_CH     = 0x800BAF40  -- u32 chapter index (0..34)
local ADDR_CLEAR_CNT  = 0x800BAF44  -- u16 >=2 unlocks 7th title item (Character Profiles)
local ADDR_DPK_NAME   = 0x800BAF47  -- char[9] DPK base filename
local ADDR_FIGHT_NO   = 0x800BAF50  -- u16 fight number (10=tuto, 20=vs, 30..230=story, 300+=gamble)
local ADDR_DPK_FLAG   = 0x800BAF56  -- u8  DPK flag arg
local ADDR_DPK_BUF    = 0x800E2640  -- loaded .DPK buffer in ADV.BIN

local ADDR_PLAYER     = 0x800BF0A8  -- +0:hp(u16) +2:mem(u16) +4:money(u32) +8:gm[204](u16)
local ADDR_HERO_NAME  = 0x800BF24C  -- char[26] SJIS
local ADDR_NAVI_NAME  = 0x800BF266  -- char[26] SJIS
local ADDR_DECKS      = 0x800BB0C8  -- 5 decks x 99 x {gm_id(u16), cnt(u16)}
local ADDR_DECK_NAMES = 0x800BDA58  -- 5 x 22 bytes
local ADDR_CUR_DECK   = 0x800C2E40  -- u16 active deck index (0..4)

-- Populate a valid player state & starter deck in RAM (for overlays entered without ADV init)
local function init_player_ram(all_gms)
  poke16(ADDR_PLAYER + 0, 50)         -- HP (500 in battle)
  poke16(ADDR_PLAYER + 2, 30)         -- Memory capacity
  poke32(ADDR_PLAYER + 4, 50000)      -- Money
  -- Default Shift-JIS names: ライド / ナビ
  pokestr(ADDR_HERO_NAME, HERO or "\x83\x89\x83\x43\x83\x68")
  pokestr(ADDR_NAVI_NAME, NAVI or "\x83\x69\x83\x72")
  local gm_val = all_gms and 5 or 0
  for i = 0, 203 do
    poke16(ADDR_PLAYER + 8 + i * 2, gm_val)
  end
  for d = 0, 4 do
    local base = ADDR_DECKS + d * 396
    for j = 0, 98 do poke32(base + j * 4, 0) end
    local name_ptr = peek32(0x8005905C + d * 4)
    if name_ptr >= 0x80010000 and name_ptr < 0x80090000 then
      local dst = ADDR_DECK_NAMES + d * 22
      for k = 0, 20 do
        local b = peek(name_ptr + k)
        poke(dst + k, b)
        if b == 0 then break end
      end
    end
  end
  local i = 0
  while i < 99 do
    local gm_id = peek16(0x8005900C + i * 4)
    if gm_id == 0xFFFF then break end
    local cnt = peek16(0x8005900C + i * 4 + 2)
    poke16(ADDR_DECKS + i * 4, gm_id)
    poke16(ADDR_DECKS + i * 4 + 2, cnt)
    if not all_gms and gm_id >= 1 and gm_id <= 204 then
      poke16(ADDR_PLAYER + 8 + gm_id * 2, cnt + 2)
    end
    i = i + 1
  end
  poke16(ADDR_CUR_DECK, 0)
end

-- PROJECT 2: scene definitions (cover all 10 overlays, all ADV modes, all graphics-text targets, FMVs, menus, endings)
local SCENES = {
  -- 0: TITLE.BIN
  title_press_start   = { ovl = 0, skip_intro = true },
  title_menu          = { ovl = 0, skip_intro = true, clear_cnt = 2,
                          press = { {360, "-"}, {8, "start"}, {60, "-"} } },
  title_scenario_sub  = { ovl = 0, skip_intro = true, clear_cnt = 2, adv_init = 1,
                          press = { {360, "-"}, {8, "start"}, {60, "-"}, {8, "circle"}, {60, "-"} } },

  -- 1: ENTRY.BIN
  entry_hero          = { ovl = 1 },
  entry_navi          = { ovl = 1, press = { {180, "-"}, {8, "start"}, {60, "-"}, {8, "circle"}, {120, "-"} } },

  -- 2: ADV.BIN (all story modes, menus, tutorial slides, choices, endings, character profiles)
  adv_ch01_opening    = { ovl = 2, adv_s1 = 1, dpk = "01001S", all_gms = true },
  adv_ch01_dialog     = { ovl = 2, adv_s1 = 1, dpk = "01001H", dpk_rec = 1, all_gms = true,
                          press = { {240, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {120, "-"} } },
  adv_map             = { ovl = 2, adv_s1 = 0, all_gms = true },
  adv_home            = { ovl = 2, adv_s1 = 2, all_gms = true },
  adv_shop            = { ovl = 2, adv_s1 = 4, all_gms = true },
  adv_center          = { ovl = 2, adv_s1 = 5, all_gms = true },
  adv_pre_duel        = { ovl = 2, adv_s1 = 3, fight_no = 30, all_gms = true },
  adv_gamble          = { ovl = 2, adv_s1 = 3, fight_no = 300, all_gms = true },
  adv_choice3         = { ovl = 2, adv_s1 = 1, dpk = "TU_810", all_gms = true,
                          press = { {150, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {90, "-"}, {8, "circle"}, {120, "-"} } },
  adv_tutorial_menu   = { ovl = 2, tuto_mode = 1, all_gms = true },
  adv_tuto_b54        = { ovl = 2, adv_s1 = 1, dpk = "TU_810", dpk_rec = 11, all_gms = true,
                          press = { {240, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {120, "-"} } },
  adv_tuto_b55        = { ovl = 2, adv_s1 = 1, dpk = "TU_810", dpk_rec = 16, all_gms = true,
                          press = { {240, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {120, "-"} } },
  adv_tuto_b72        = { ovl = 2, adv_s1 = 1, dpk = "TU_820", dpk_rec = 31, all_gms = true,
                          press = { {240, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {120, "-"} } },
  adv_ch16_mid        = { ovl = 2, adv_s1 = 1, dpk = "16001S", all_gms = true },
  adv_ch29_late       = { ovl = 2, adv_s1 = 1, dpk = "29001S", all_gms = true },
  adv_ending_win      = { ovl = 2, adv_s1 = 1, dpk = "36109W", all_gms = true },
  adv_ending_lose     = { ovl = 2, adv_s1 = 1, dpk = "36109L", all_gms = true },
  adv_char_profiles   = { ovl = 2, char_prof = 1, all_gms = true },

  -- 3: FIGHT.BIN
  fight_story         = { ovl = 3, fight_no = 30, all_gms = true },
  fight_card_detail   = { ovl = 3, fight_no = 30, all_gms = true,
                          press = { {600, "-"}, {8, "triangle"}, {90, "-"} } },
  fight_pause_help    = { ovl = 3, fight_no = 30, all_gms = true,
                          press = { {600, "-"}, {8, "start"}, {90, "-"} } },
  fight_final_boss    = { ovl = 3, fight_no = 230, all_gms = true },

  -- 4: MEMEDIT.BIN (menu: 0=デッキ設定, 1=デッキ複製, 2=デッキリセット, 3=デッキ名登録)
  memedit_main        = { ovl = 4, all_gms = true },
  memedit_card_info   = { ovl = 4, all_gms = true,
                          press = { {360, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {90, "-"}, {8, "triangle"}, {120, "-"} } },
  memedit_rename      = { ovl = 4, all_gms = true,
                          press = { {360, "-"}, {8, "down"}, {45, "-"}, {8, "down"}, {45, "-"}, {8, "down"}, {45, "-"}, {8, "circle"}, {60, "-"}, {8, "circle"}, {150, "-"} } },

  -- 5: SAVELOAD.BIN (0x8006BFE2: 0 = Save/Load menu, 1 = Load-only from Title Continue)
  saveload_save       = { ovl = 5, sl_mode = 0, all_gms = true, adv_init = 1 },
  saveload_load       = { ovl = 5, sl_mode = 1, all_gms = true, adv_init = 1 },
  adv_to_save         = { ovl = 2, adv_s1 = 11 },

  -- 6: TRADE.BIN
  trade_main          = { ovl = 6, all_gms = true },

  -- 7: GALLERY.BIN
  gallery_grid        = { ovl = 7, all_gms = true },
  gallery_status      = { ovl = 7, all_gms = true, press = { {240, "-"}, {8, "triangle"}, {120, "-"} } },
  gallery_art         = { ovl = 7, all_gms = true, press = { {240, "-"}, {8, "square"}, {240, "-"} } },

  -- 8: VERSUS.BIN
  versus_setup        = { ovl = 8, all_gms = true },

  -- 9: STFROL.BIN
  stfrol_credits      = { ovl = 9, prev_ovl = 2, stfrol_sel = 0 },
  stfrol_tutorial_fmv = { ovl = 9, prev_ovl = 0, stfrol_sel = 1 },
}

-- Resolve target scene (or dynamic DPK / FIGHT / CHAPTER override)
local cfg = nil
if SCENE and SCENE ~= "" then
  cfg = SCENES[SCENE]
  if not cfg then error("warp.lua: unknown SCENE=" .. tostring(SCENE)) end
  if CHAPTER then cfg.chapter = CHAPTER end  -- the scene as it is in that chapter
  if FIGHT then cfg.fight_no = FIGHT end
  if ADV_INIT then cfg.adv_init = ADV_INIT end  -- 1: the scenario is under way (what follows a duel, not the opening)
elseif DPK and DPK ~= "" then
  cfg = { ovl = 2, adv_s1 = 1, dpk = DPK, dpk_rec = DPK_REC, all_gms = true }
elseif FIGHT then
  cfg = { ovl = 3, fight_no = FIGHT, all_gms = true }
elseif CHAPTER then
  cfg = { ovl = 2, adv_s1 = 0, chapter = CHAPTER, all_gms = true }
end

local warped = (cfg == nil)  -- no SCENE: sav-cases mode (flag check + cheats only)
local adv_patched = false
local dpk_rec_patched = false
local pressed_queued = false
local extra_shots, extra_end = {}, nil

if cfg then
  -- Hook 1: main() overlay dispatch at 0x8001B640 (SLPS_015.75 resident code)
  L.on_exec(0x8001B640, function()
    if warped then return end
    local regs = PCSX.getRegisters()
    init_player_ram(cfg.all_gms)
    if cfg.skip_intro then poke16(ADDR_SKIP_INTRO, 1) end
    if cfg.clear_cnt then poke16(ADDR_CLEAR_CNT, cfg.clear_cnt) end
    if cfg.prev_ovl ~= nil then poke32(ADDR_PREV_OVL, cfg.prev_ovl) end
    if cfg.sl_mode ~= nil then poke(ADDR_SL_MODE, cfg.sl_mode) end
    if cfg.char_prof ~= nil then poke32(ADDR_CHAR_PROF, cfg.char_prof) end
    if cfg.tuto_mode ~= nil then poke32(ADDR_TUTO_MODE, cfg.tuto_mode) end
    if cfg.stfrol_sel ~= nil then poke32(ADDR_STFROL_SEL, cfg.stfrol_sel) end
    if cfg.adv_init ~= nil then poke32(ADDR_ADV_INIT, cfg.adv_init) end
    if cfg.fight_no ~= nil then poke16(ADDR_FIGHT_NO, cfg.fight_no) end
    if cfg.chapter ~= nil then poke32(ADDR_ADV_CH, cfg.chapter) end
    regs.GPR.n.s0 = cfg.ovl
    warped = true
    L.log("WARP " .. (SCENE or DPK or tostring(FIGHT or CHAPTER)) .. " ovl=" .. cfg.ovl .. " frame=" .. L.frame)
    if cfg.press and not pressed_queued then
      pressed_queued = true
      for _, step in ipairs(cfg.press) do
        L.press(step[2], step[1])
      end
    end
    -- EXTRA="down circle ..": more buttons, GAP frames apart ("-" waits, "-300" waits 300). With SHOOT=1 the screen
    -- is shot before the first and after each, just before the next press: k000.png, k001_down.png, ...
    if EXTRA then
      local t = L.frame + (LEAD or 420)
      for _, step in ipairs(cfg.press or {}) do t = t + step[1] end
      L.press("-", LEAD or 420)
      extra_shots[t - 2] = "k000.png"
      local i = 0
      for button in EXTRA:gmatch("%S+") do
        local wait = button:match("^%-(%d*)$")
        local hold = wait and 0 or 8
        local gap = wait and wait ~= "" and tonumber(wait) or GAP or 75
        if not wait then L.press(button, hold) end
        L.press("-", gap)
        t, i = t + hold + gap, i + 1
        extra_shots[t - 2] = string.format("k%03d_%s.png", i, wait and "wait" or button)
      end
      extra_end = t
    end
  end)

  -- Hook 2: ADV.BIN auto-trigger loop (0x800C8260) + mode switch (0x800C82DC).
  -- Guarded by ADDR_CUR_OVL == 2 so it never fires in other overlays.
  -- Not for a chapter from its beginning (CHAPTER with ADV_INIT=0): that one starts with its automatic events.
  if cfg.ovl == 2 and cfg.adv_s1 ~= nil and not (CHAPTER and ADV_INIT == 0 and not SCENE) then
    L.on_exec(0x800C8260, function()
      if adv_patched or peek32(ADDR_CUR_OVL) ~= 2 then return end
      local cnt = peek32(0x800C29A8)
      if cnt > 0 and cnt < 32 then
        for i = 0, cnt - 1 do
          poke(0x800C29A8 + 0x17 + i * 0x14, 1)
        end
      end
    end)
    L.on_exec(0x800C82DC, function()
      if adv_patched or peek32(ADDR_CUR_OVL) ~= 2 then return end
      adv_patched = true
      local regs = PCSX.getRegisters()
      if cfg.all_gms then init_player_ram(true) end
      if cfg.chapter ~= nil then poke32(ADDR_ADV_CH, cfg.chapter) end
      if cfg.fight_no ~= nil then poke16(ADDR_FIGHT_NO, cfg.fight_no) end
      if cfg.dpk ~= nil then
        pokestr(ADDR_DPK_NAME, cfg.dpk)
        poke(ADDR_DPK_FLAG, cfg.dpk_flag or 0)
      end
      regs.GPR.n.s1 = cfg.adv_s1
      L.log("ADV_DISPATCH s1=" .. cfg.adv_s1 .. " dpk=" .. tostring(cfg.dpk) .. " frame=" .. L.frame)
    end)
  end

  -- Hook 3: Optional jump to record N inside a loaded DPK.
  -- Hooks 0x800C9994 (next-record loader, AFTER the DPK is loaded into 0x800E2640) and
  -- patches record 0's next_idx byte (+0xF9) so the first advance jumps straight to dpk_rec.
  if cfg.ovl == 2 and cfg.dpk_rec ~= nil then
    L.on_exec(0x800C9994, function()
      if dpk_rec_patched or peek32(ADDR_CUR_OVL) ~= 2 then return end
      dpk_rec_patched = true
      poke16(ADDR_DPK_BUF + 0x26, 0)         -- choice_count = 0
      poke(ADDR_DPK_BUF + 0xF9, cfg.dpk_rec) -- next_idx = target record
      L.log("DPK_REC_JUMP target=" .. cfg.dpk_rec .. " frame=" .. L.frame)
    end)
  end
end

-- STOCK='5-11': the shop sells exactly these records of its table (0..26), whatever the chapter.
if STOCK then
  local lo, hi = STOCK:match("(%d+)%-(%d+)")
  lo, hi = tonumber(lo), tonumber(hi)
  local function on_check(pc, fn)
    L.on_exec(pc, function()
      if peek32(ADDR_CUR_OVL) ~= 2 then return end
      local r = PCSX.getRegisters().GPR.n
      local i = (r.s1 % 0x200000 - 0xDC590) / 398
      fn(r, i >= lo and i <= hi)
    end)
  end
  on_check(0x800D2DB8, function(r, sold) r.v0 = sold and 1 or 0 end)  -- on sale on this day
  on_check(0x800D2DDC, function(r) r.v0 = 0 end)                      -- story far enough
  on_check(0x800D2DEC, function(r) r.v1 = r.v0 end)                   -- this shop's kind of pack
end

-- CHAPTER=N with ADV_INIT=0: a new scenario that begins with chapter N, its events as the game sets them up. The game
-- zeroes the chapter, then calls its event loader (0x800CD764, a0 = chapter): the first call gets N instead.
if CHAPTER and ADV_INIT == 0 then
  local begun = false
  L.on_exec(0x800CD764, function()
    if begun or peek32(ADDR_CUR_OVL) ~= 2 then return end
    begun = true
    poke32(ADDR_ADV_CH, CHAPTER)
    PCSX.getRegisters().GPR.n.a0 = CHAPTER
  end)
end

-- WIN=1 / LOSE=1: that side's master enters the battle with 0 HP. The words are read once, at the start of the battle.
if WIN or LOSE then
  L.on_exec(WIN and 0x800CC00C or 0x800CBF9C, function()
    if peek32(ADDR_CUR_OVL) == 3 then poke16(WIN and 0x800EAACE or 0x800EAACC, 0) end
  end)
end

-- PROJECT 4: opt-in cheats
local function cheats()
  if FAST then
    poke32(ADDR_PLAYER + 4, 99999)
  end
  if GOD then
    poke16(ADDR_PLAYER + 0, 99)
    if peek32(ADDR_CUR_OVL) == 3 then
      poke16(0x800EAACC, 999) -- Player 1 battle HP
    end
  end
end

local last
L.on_frame(function(n)
  cheats()
  if SHOOT and extra_end then
    if extra_shots[n] then L.shot(extra_shots[n]) end
    if n >= extra_end then L.stop() end
  end
  if SCENE_FLAG then
    local ok = warped and peek(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
