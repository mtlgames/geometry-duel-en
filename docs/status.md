# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. v1.0 is published (2026-12-30, D21): https://github.com/mtlgames/geometry-duel-en/releases/tag/v1.0.
  The repo is public. The zip downloaded from the release page has the SHA-1 recorded below.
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
  - Phase 3 (2026-12-29): `python -X utf8 tools/build.py` rebuilt the unchanged Japanese disc in `build/geometry_duel_en.cue` + `.bin`. All 512,891,232 bytes match the original (SHA-1 `994dde209bc2c2d533bb768ed94dbcf858b25ae7`). Cold boot reached the title menu (`work/qa/smoke/final.png`). `tests/test_identity.py` checks a fresh build and the guard on the `CHIM/LOGO.STR` directory repair (see `docs/re/containers.md`). A disposable `CHIM/CARD.DAT` marker appeared at LBA 24, confirming the packer reads the staged tree.
  - Phase 4 (2026-12-29): `tools/extract.py` and vendored `tools/tbl.py` produced 342 JSON files in `script/` (2,953 translation candidates + 45 data entries, 162,969 payload bytes). `tests/test_extract.py` passed all 16 checks on a fresh unpack. See `docs/re/text.md` for fields, offsets, pointer coverage and exclusions. Corrected DPK dialogue to 200 bytes including NUL (134 records have link IDs at +0xcc). Updated viewer cold boot passed 5/5 in `work/qa/strview_extract/`.
- Phase 5 (2026-12-29) passed. See `docs/re/marker.md` and `docs/boxes.tsv`. The paired 6 px font preserves SJIS and numeric display. The marker run found and added MEMEDIT Back (now 2,999 rows). The gate verified 2,944 markers in a fresh unpack, 168 glyph positions in-game and 70 groups with zero box errors. Ordinary boot smoke and 45 interpreter cases passed. Proofs in `work/qa/marker/`, separate image in `build/marker/`. Five groups have viewer-only evidence, including 206 dormant candidates and nine preloaded labels. Recheck if a live window appears.
- Phase 6 (2026-12-29) passed: `python -X utf8 tools/phase6.py` (about a minute). Two outside reviews found 5 and then 1 Important issues; all are fixed.
  - Text: all 2,999 entries checked, 0 lint problems. English sits in `script/*.json` and `script/dpk/*.json` with free wrapping (`{br}` only where a break must fall); `tools/wrap.py` holds each box's layout, fields and limits. The 190 `card_flavor` texts stay Japanese (D10, never shown).
  - Reviews: codex read all 12 dialogue batches (`tools/review.py batch`), all 13 story chapters (`tools/review.py story`) and the movie text (`tools/review.py movie`). Chapters follow the order of events, with each branch labelled (`story_key` in `tools/batches.py`, "Story order" in `docs/re/text.md`). Every chapter's last verdict is ok, with no Critical or Important finding, and the check now also fails on an open or outdated movie review (`review.py movie-ok`). 3 Minor wording notes are open in `docs/polish.md`.
  - Terms: "Attack Power" and "Active GM" in full in menus, card effects and movie (D18). Any change to the movie text needs `review.py movie` again.
  - Graphics: GFX-01..12 redrawn by `tools/gfx.py`. Seen in the game on a test disc (`gfx.py disc build/gfx`): title, both name entries, slides B_54/B_55/B_72, defense banner, round badges, gallery legend. Not seen yet: attack and motion banners, deck rename (GFX-04), deck and trade icons (GFX-05/06), the F icon (GFX-07).
  - Concept art (GFX-13): of the 204 gallery sheets, 174 have the designers' notes in English, sheet 021 only has faint scraps wiped, and 29 have no Japanese and are unchanged (`script/gfx/genga/`, drawn by `tools/genga.py`). A second agent compared the 174 with their originals, and its findings (64 sheets) are fixed. Codex compared sheet 021 (ok). Seen in the game: sheet 6 (gallery, select a GM, Square).
  - Movies: `script/fmv/` has the tutorial narration (31 timed lines with speaker), every Japanese label on its picture (30 burned-in captions and the filmed game screens) and the credits. `tools/fmv.py check` proves the labels on the decoded frames; `fmv.py sheet` shows them. `OP.STR` has no speech.
- Phase 7 (2026-12-30) passed: `python -X utf8 tools/phase7.py` (about 2 minutes). See `docs/re/insertion.md`.
  - `tools/build.py` now builds the English disc: 2,755 strings (164 moved into the card-commentary block), graphics
    and concept art, player names drawn as ASCII, both name keyboards opening on ABC, and English painted on the
    tutorial and credits movies at run time. The xdelta patch is 3.1 MB and `patchaudit.py` finds no original data.
  - The 3 open polish notes and the new story-pass notes are settled; every chapter has a current verdict.
  - Seen on screen from a cold boot: title menus, both name entries and the deck rename, story dialogue with a
    typed name, shop, map, pre-duel, battle HUD / card detail / pause / help, deck editor and prompts, save, load,
    trade and versus messages, gallery (grid, status, one art sheet, exit prompt), the tutorial movie (1,264 frames
    matched the reference, no Japanese) and the whole credits scroll.
  - Phase 8 (2026-12-30) passed (`d39d6f9`): full screen/script/menu/stress-save tour (`tools/tour.py`, 460 sheets
    paired with JP twins, `work/qa/manifest.tsv`), all 2,755/2,755 strings shown (`textcover.py`, 0 waived), `boxes.py`
    0 problems, `tools/leftover.py` clean, all 460 visual-QA sheets and 13 story-pass chapters passed by Codex, and the
    remaining Phase 7 review Minor items (letter-by-letter deck rename in `tools/deck.asm`, moved-string/reference
    checks in `tests/test_references.py`, real-width name wrapping) fixed in `58409fd`/`f3dc22a`/`d39d6f9`.
  - Phase 9 (2026-12-30) passed: `python -X utf8 tools/release.py --version 1.0 --force` exited 0.
    - Agent playtests covered cold boot + title/gallery/name entry + all 35 chapters (`c00`..`c34`), final boss, ending
      and full credits scroll (`work/play/rc_coldboot`, `rc_c02_08`, `rc_c09_15`, `rc_c16_22`, `rc_c23_28`,
      `rc_c29_34b`). All 6 flagged items were verified against the original Japanese disc as original behavior and
      recorded in `docs/bugs.md`.
    - 4 page screenshots committed in `docs/screenshots/01-title.png`..`04-menu.png`; `qa_gate.py scope` reports 0
      scenes to re-tour; `docs/polish.md` and `docs/bugs.md` all ticked.
    - Built & verified `build/geometry_duel_en.bin` (512,891,232 bytes, CRC32 `81C81272`, SHA-1
      `6eb332825916a0b77a63ae4cf7daa394fbd50ea1`), `release/Geometry_Duel_EN_v1.0.xdelta` (3,307,494 bytes, SHA-1
      `d7622b9b1f71715d1a194d93e2d57cd991856b29`, re-applied and verified byte-for-byte, `patchaudit.py` clean), and
      `release/Geometry_Duel_EN_v1.0.zip` (3,310,036 bytes, SHA-1 `0b45e530fad0d7fe6726ee5f3d3f2d01312605d9`).
- **Next:** player reports (GitHub issues). After the release, `clean.py` frees `build/`, most of `work/` and the
  downloaded tools. To work on the game again: `fetch_emu.py` for `pcsx --version qa-3`, `armips --version v0.11.0` and
  `xdelta3 --version v3.1.0`, unpack the disc (AGENTS.md, Paths), then `tools/build.py`. Until then `tools/check.py`,
  and so the pre-commit hook, may fail. Kept: `work/saves`, `work/states`, the QA verdicts and their sheets.
- **Open bugs:** none (both Phase 7 review Minor findings were fixed in `58409fd`).
- **Waiting on the user:** (not blocking) a few staff names have no published English spelling and use the most common reading (D14).
  Also not blocking: keyboard input in the emulator's own window was not tried: it needs a person,
  since the window ignores keys posted while unfocused. Scripted input works. To check: open `tools/pcsx/pcsx-redux.exe`,
  load the disc's .cue and press Enter (expected Start; the binding was not checked here).
