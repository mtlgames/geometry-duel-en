# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started (phase 2 passed 2026-12-29). No build yet.
- **Done:**
  - Phase 0 (2026-12-29): repo set up, tools fetched into `tools/`, emulator self-check passed on original disc, disc unpacked to `work/disc/tree`.
  - Phase 1 (2026-12-29): full recon recorded in `docs/re/` (`memory-map.md`, `containers.md`, `font-and-rendering.md`, `text.md`, `graphics.md`, `debug-leads.md`). Key verified facts:
    - No prior English patch or community tools. No compression anywhere on the disc.
    - `SLPS_015.75` loads at `0x80010000..0x80091800` (`$gp=0x80091694`, BSS `0x80091698..0x800c6690`). All 10 `BIN/*.BIN` overlays load at `0x800c6690` via `main()`'s dispatch table at `0x80059070`; `sHeap_init` (`0x800280f0`) places the heap right after `0x800c6690 + overlay_loaded_size`.
    - All `.VDF` archives are sector-aligned with 24-byte FATs in `SLPS_015.75@0x80086abc` (`DATA/*`), `ADV.BIN@0x800e257c` (`ADV/*`), and `GALLERY.BIN@0x800ca5f0` (`GALLERY/GENGA.VDF`). `CHIM/*.DAT` and `DATA/TIMA/F_TIMAL1..3.TIM` are raw concatenated `.TIM` packs.
    - 100% of player-visible text renders through one function (`SLPS_015.75@0x8001c0f0`, 106 callers across EXE + 9 overlays) using an embedded 11×11 1bpp Shift-JIS font (`0x800590f4..0x8006bccb`) blitted into 4bpp 12×13 VRAM cells. BIOS `Krom2RawAdd` / `KanjiFntFlush` and `FntPrint` (`sdebug_testdialog`) are unused/debug-only.
    - Text: `ADV/DPK.VDF` holds 332 `.DPK` scripts (exact `36 + N*314` B, 2,017 records, 49 choices in 3×21 B slots, 5 titles; placeholders `※`=hero `0x800bf24c`, `＃`=navi `0x800bf266`, `\r\n`=newline); `SLPS_015.75` holds ~554 `.rodata` strings + 38 fixed-width `.data` UI labels; 9 `BIN/*.BIN` overlays hold menu/UI/name-entry/shop strings (`STFROL.BIN` has none).
    - Graphics survey (`docs/re/graphics.md`): 12 in-scope graphics-text targets (`TITLE.DAT`, `BGMAIN`/`BGMAIN2`/`MNAME`, `KIOKU`/`TRADE` & `ICON`/`F_TIMAL3` kanji icons, `F_TIMAL1` battle phase banners, `GLYBG`, `BACK2` tutorial slides `B_54`/`B_55`/`B_72`) plus `STAFF.STR` credits (English) and `TUTO.STR` voiced tutorial (runtime GPU subtitles in `STFROL.BIN` recommended to avoid patch carry bloat).
  - Phase 2 (2026-12-29): full debug tool built and verified (`41/41 ok`: 39 cold-boot scene savestates + proof shots in `work/states/` with 0 duplicate frames + 2 edited save cases):
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: hooks `main()` overlay dispatch (`0x8001B640`), `ADV.BIN` auto-trigger/mode switch (`0x800C8260`/`0x800C82DC`), and `DPK` record jump (`0x800C9994`) to reach all 10 overlays, every ADV mode (map, home, shop, battle center, pre-duel, gamble, 3-choice, tutorial menu + `B_54`/`B_55`/`B_72` slides, chapters, endings, character profiles), battle HUD/card detail/pause/final boss, deck editor/card info/rename, save/load, trade, gallery grid/status/art, versus, and both FMVs (`STAFF.STR`, `TUTO.STR`), plus dynamic `DPK`/`DPK_REC`/`CHAPTER`/`FIGHT`/`GOD`/`FAST` vars.
    - `tools/debug/save.py` + `tools/debug/save_layout.md` + `tests/test_save_editor.py`: full 3-slot `.mcd` save editor (`BISLPS-01575GMD-DATA`, 16 RAM chunks, big-endian total-GM header, `sum_u8`/`xor_u8` checksums). Game-written base save in `work/saves/base.mcd`; edited saves `work/saves/test_ch1_rich.mcd` and `work/saves/test_late_full.mcd` boot-verified through Title → Scenario → Continue → Slot 0 → `ADV.BIN` (`0x8006BFC0=02`).
    - `tools/debug/strview.lua` + `tools/debug/strview.py`: cold-boot in-game string viewer rendering any DPK records or resident RAM strings through `ADV.BIN@0x800CC1C8` (`0x8001C0F0`) in one run with `TEXT <id>` logs and per-string screenshots (verified 9/9 crisp shots in `work/qa/strview_verify/`).
- **Next:** Phase 3 (Identity build): write `tools/build.py` (unpack + `mkpsxiso` repack with no edits) and an identity test proving the rebuilt `.bin` is byte-identical to `rom/Geometry Duel (Japan).bin`.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the emulator's own window was not tried: it needs a person,
  since the window ignores keys posted while unfocused. Scripted input works. To check: open `tools/pcsx/pcsx-redux.exe`,
  load the disc's .cue and press Enter (expected Start; the binding was not checked here).
