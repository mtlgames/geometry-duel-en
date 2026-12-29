# Skill Gotchas

- `references/pipeline.md` §Extract and §Marker: a three-kana scan missed a four-byte kanji/kana Back label between jump tables. Trace original draw pointers as well as scanning strings.
- `references/platform-ps1.md`: PCSX-Redux exposes MIPS register 30 as `regs.GPR.n.s8`, even when the disassembler calls it `$fp`.

- `references/platform-ps1.md`: dumpsxiso 2.30 can put an LBA-zero alias outside `<directory_tree>`. mkpsxiso then silently omits its directory record despite a correct image size. Check directory sectors (here CHIM at LBA 23) and preserve EDC/ECC.

- `references/emulator-qa.md`: PCSX-Redux `L.on_exec` hooks cannot redirect execution via `regs.pc = ...`; modify RAM flags or GPR arguments read by native code instead.
- `references/emulator-qa.md`: On PS1 games where all overlays load to one base address (here `0x800c6690`), every `L.on_exec` hook registered on an overlay address must guard on the current-overlay ID at entry so it never fires in another overlay.
- `references/emulator-qa.md`: PS1 `scph5500.bin` BIOS boot takes ~804 frames before `SLPS_015.75` reaches `main()`, so cold-boot warp runs need >= 1400 frames.
- `references/pipeline.md` §Extract: check the bytes after the terminator across every record before setting a field limit. A link ID at +0xcc looked like dialogue padding in 1,883 of 2,017 DPK records.

- `references/translation.md` §Voiced FMV: faster-whisper 1.x breaks on PyAV 15+ (`metadata_errors`). Pass it a numpy array of 16 kHz samples instead of a file name. `large-v3` died without a message on 2 GB of free RAM; `large-v3-turbo` with `int8_float16` transcribed 4 minutes in under one.
- `references/translation.md` §Voiced FMV: whisper's segment times span pauses. Transcribe short clips with `word_timestamps` and cut at gaps over 0.25 s for subtitle times.
- `references/graphics.md` §Survey: one texture row can feed two elements. Here the round badges show the first 16 px of the phase banners. A disc with numbered cells painted over the sheet showed it in one run.
- `references/translation.md` §Review: reviewers' suggested English can drop a negation (`ファイター以外`). Check every suggestion against the Japanese before `batches.py fix`.
- `assets/batches.py`: any TSV under `script/` with `id` and `jp` columns is read as a script file. Name the key column otherwise in side tables.
- `assets/batches.py` `check`: a glossary term inside a longer listed term was flagged. The copy here lets the longer row rule (`check_glossary` block, `longer`).
- `references/translation.md` §Voiced FMV: decode the movie and compare each label's ink pattern frame by frame. It gave the exact first and last frame of every caption, fades included; hand-read frame numbers were off by up to 50.
- `references/graphics.md` §Edit and re-import: scanned art with handwritten notes redraws well from a table of cover, text box, Japanese and English. Refill covers from the clean pixels around them, except printed banners and plain panels, which need their own commonest colour. A second agent comparing before and after found something on 64 of 175 sheets, mostly wiped drawing lines.
- `references/translation.md` §Review: order the story chapters by event, not by file name (W and L sorted before S, so results came before the match).
- `references/translation.md` §Voiced FMV: a cover over burned-in captions must outlast the fade. A correlation threshold missed 1 to 4 faint frames at the ends of 24 of 30 captions; look at the frame just before and just after each cover.
- `references/translation.md` §Review: a review file nobody gates on gets waived. Make the phase check read the movie review too, and fail when the text changed after it.
- `references/platform-ps1.md`: the stock Psy-Q STR player shows 24-bit frames (DISPENV width 480 for 320 px), so GPU sprites cannot subtitle it. Paint each 16 px strip before the slice callback's `LoadImage`; the sector header's frame number (+8) latched at `DecDCTin` matches ffmpeg's frame index + 1.
- `references/platform-ps1.md`: check where a register holds menu state before hunting RAM: the name entry's page was `s0` in the main loop, so a RAM diff across pages found nothing.
- `references/platform-ps1.md`: an LBA-0 alias file (here `CHIM/LOGO.STR`) changes when any early file changes. Leave it out of per-file disc diffs.
- `references/emulator-qa.md`: `L.dump_ram` wrote no file on PCSX-Redux. Write `PCSX.getMemPtr()` out with `io.open` instead.
- `assets/visual-qa-brief.md`: agents in parallel share one scratchpad. Give each its own folder: a helper called `genga.py` there shadowed the repo's module for another script.
- `scripts/romdiff.py`: its byte-by-byte loop over changed sectors is slow on a 125 MB disc file; `tools/romdiff.py` here compares each sector by slices first (fixed in the repo copy only, not the skill).
- `references/emulator-qa.md` §Debug tool: a story script with branches shows every line in one boot if each record's next-record byte is rewritten to the record after it. Pin values the branches read (here the last duel's result, -1), or a script loops.
- `scripts/vqa.py`: a 1x sheet of nine 320x240 frames came back "unreadable" for 90 of 107 menu sheets once paired with its Japanese twin. Use 2x, one column, three frames.
- `assets/visual-qa-brief.md`: don't ask for boxes "the same size as the original's". Games size menu bars to their text, and every shorter English bar got reported.
- `scripts/play.py`: it starts the emulator without `--debugger`, so a cheat cannot use `L.on_exec`. Patch the loaded overlay from `L.on_frame` instead.
- `scripts/jp_left.py`: the free-text labels of a kept list need reading: 9 runs filed as "machine code" by offset were real words (placeholder rows).
- `scripts/boxes.py`: feed it the lines as wrapped by the build, once per box, not the script's unwrapped English.
- `references/platform-ps1.md`: Unicorn can report a stale PC when `emu_start` stops at `until`; hook the stop address instead. On Windows its handled access violations make pytest faulthandler print traces.
