# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started (phase 0 passed 2026-12-29). No build yet.
- **Done:** repo set up, tools fetched into `tools/`, emulator self-check passed on the original disc (Start skips the
  opening and reaches the title), disc unpacked to `work/disc/tree`.
- **Next:** phase 1. Leads from one raw Shift-JIS scan (runs of 5+ characters, a third or more kana, so kanji-only and
  short strings are not counted) and the file list; nothing traced in code yet:
  - Text is plain, uncompressed Shift-JIS. `ADV/DPK.VDF`: story script, 3605 runs, about 52k characters. `SLPS_015.75`:
    467 runs, about 18k (some is card flavour text, for example at 0x6c14; the count may include noise). Menus and system
    messages: every `BIN/*.BIN` except STFROL, which had no hits (its credits may be graphics).
  - `BIN/ADV.BIN` starts with the string "hello adv:Debug mode on": look for a leftover debug mode (phase 2).
  - `ADV/IFS.VDF` holds flag- or script-like records ("0100 1h"-style ids) and stray PC environment strings.
  - `BIN/ENTRY.BIN` is the navigator name entry (hiragana, katakana, kanji, alphanumeric, symbol pages).
  - Hits in `.TIM`, `PERSON.VDF`, `BACK2.VDF`, `KIOKU.DAT` and `TRADE.DAT` look like image pixels, not text.
  - Code: `SLPS_015.75` plus overlays `BIN/*.BIN` (ADV, FIGHT, ENTRY, MEMEDIT, SAVELOAD, TITLE, TRADE, VERSUS, GALLERY,
    STFROL). Containers: `ADV/*.VDF`, `DATA/*.VDF`, `CHIM/*.DAT`.
  - Video: `CHIM/OP.STR`, `STAFF.STR`, `TUTO.STR` (82 MB, maybe a voiced tutorial that needs subtitles), `LOGO.STR`.
    Audio: `ADV/INTER.XA` (82 MB).
  - The title logo is already English (GEOMETRY DUEL) with a red katakana subtitle under it.
  - Cold boot path: skip the opening with Start, title, a six-item main menu, a new game/continue-style choice, then the
    hero's name entry. Pressing Start every 200 frames gets there by about frame 2900 and then stays on its confirm box.
  - Web: Takara, 1998-10-29, sources call it a tactical RPG or a digital trading card game, with first-person adventure
    scenes; PSX Data Center lists 1-2 players. Two searches found no earlier English patch; romhacking.net's own listing
    was not opened.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the emulator's own window was not tried: it needs a person,
  since the window ignores keys posted while unfocused. Scripted input works. To check: open `tools/pcsx/pcsx-redux.exe`,
  load the disc's .cue and press Enter (expected Start; the binding was not checked here).
