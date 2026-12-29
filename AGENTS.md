# Geometry Duel (PS1, SLPS-01575) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`; `python tools/skill.py` prints the directory holding its SKILL.md). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Once per clone: `git config core.hooksPath tools/hooks`
- Setup:    `python -X utf8 tools/doctor_check.py`  (phase 0 check, boots the original disc)
- Check:    `python -X utf8 tools/check.py`  (dump hash, tests; the pre-commit hook runs this)
- Extract:  `python -X utf8 tools/extract.py --out work/redump` (choose an empty directory, compare with `script/`)
- Build:    `python -X utf8 tools/build.py`  -> build/geometry_duel_en.cue + .bin  (English; see docs/re/insertion.md)
- Phase 7: `python -X utf8 tools/phase7.py`  (check, fresh build, strings and write ranges on disc, boot)
- Identity: `python -X utf8 -m pytest -q tests/test_identity.py`  (fresh unpack, repack and byte comparison)
- Marker: `python -X utf8 tools/marker.py build`, `python -X utf8 tools/debug/measure.py --suite`, `python -X utf8 tools/marker.py check` (see docs/re/marker.md)
- Text: `python -X utf8 tools/batches.py lint|split|check|merge|fix|chapters` (`--help`), box layout in `tools/wrap.py`; reviews: `python -X utf8 tools/review.py batch b001 ..|story`
- Graphics: `python -X utf8 tools/gfx.py` (redraws to `work/gfx/`, checks them), `python -X utf8 tools/gfx.py disc build/gfx` (test disc)
- Concept art: `python -X utf8 tools/genga.py view|draw|pair N ..|check`; movie labels: `python -X utf8 tools/fmv.py check|sheet OUT.png FRAME ..`
- Phase 6: `python -X utf8 tools/phase6.py`  (text, movies, graphics, concept art, story pass)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/geometry_duel_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- States:   `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom "rom/Geometry Duel (Japan).cue" --warp tools/debug/warp.lua --out work/states --jobs 3 --debugger --resume --sav-cases "work/saves/test_*.mcd" --sav-route "1400 -;8 start;350 -;8 start;350 -;8 start;90 -;8 circle;90 -;8 down;40 -;8 circle;450 -;8 circle;120 -;8 circle;450 -;8 circle;450 -" --sav-flag 0x8006BFC0=02`
- Strview:  `python -X utf8 tools/debug/strview.py --out work/qa/strview --dpk 01001S:0-4` (save editor: `tools/debug/save.py`)
- QA (docs/re/qa.md): `python -X utf8 tools/tour.py [RUN ..] [--jp]` (every string and menu, sheets, coverage), `python -X utf8 tools/leftover.py` (Japanese left), `python -X utf8 tools/playtest.py` (chapter starts)
- Release:  `python -X utf8 tools/release.py --version X.Y`  (never publish without the user); clean up: `python -X utf8 tools/skill.py clean.py` (lists; `--yes` deletes)

## Paths
- Original disc: `rom/Geometry Duel (Japan).cue` + `.bin` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Unpacked disc: `work/disc/tree`, layout `work/disc/layout.xml`; from `work/disc`: `../../tools/mkpsxiso/mkpsxiso-2.30-win64/dumpsxiso.exe -x tree -s layout.xml "../../rom/Geometry Duel (Japan).cue"`.
- Emulator: this repo's own copy in `tools/pcsx/` (PCSX-Redux QA fork qa-3, https://github.com/mtlgames/pcsx-redux/releases/tag/qa-3), BIOS `tools/bios/scph5500.bin`. Other tools: mkpsxiso v2.30, armips v0.11.0, xdelta3 v3.1.0. All gitignored; restore with `python -X utf8 tools/skill.py fetch_emu.py pcsx|psx-bios|mkpsxiso|armips|xdelta3 [--version V]`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose. Independent reviews: codex, through the skill's `review_agent.py`.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Emulator runs queue for machine-wide slots shared with other projects: start them in the background, get many shots from one run, never raise `EMU_SLOTS`.
- Claude Code here trims long command output and whole-file reads: print only what you need, read files in parts, and say so in every dispatch.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
