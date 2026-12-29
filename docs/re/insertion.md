# Insertion (phase 7)

`tools/build.py` unpacks the original, runs `insert.apply(tree)` then `gfx.apply(tree)`, and repacks.
`tools/phase7.py` proves the result: every string on the built disc, no write outside the listed ranges.

## Disc check (`tools/phase7.py`)

- The build records every write and the bytes it replaces (`writes.py`); `romdiff.py` checks that log against each
  file: original bytes, no overlap, nothing overwritten later, no changed byte without a write.
- Code and text: a string that stays may change only its slot, a moved one only its pointer words.
- Graphics: each file must equal the redraws of a fresh original, and those may change only the bits of the TIM
  rectangles and concept-art masks, in every row of `phase7.REDRAWS`. A new graphics row goes in that table.

## Text (`tools/insert.py`)

- Lines are padded to even length (the renderer reads pairs). A two-byte letter starts on an even byte.
- A line that fills the renderer's rows (dialogue 42, skill effects 20) has no CRLF: it breaks by itself.
- A line whose Japanese starts with fullwidth spaces keeps that visual centre.
- Lines are wrapped for a 12-letter name. The same line with a 12-letter Japanese name is twice as wide: it may break
  inside a word, but `wrap.problems` keeps it inside the box.
- Save slot labels keep the Japanese length: the game sizes the slot's bar by it.
- A string too long for its slot moves to 0x8001034C..0x80011C00 and its pointer words are rewritten. All 164 were
  reached by pointer words only: no `lui`/`addiu` pair loads any of them (`tests/test_references.py`).
- Card commentaries (D10) are gone from the disc: that whole block is ours.

## Engine patches

| Where | What |
|---|---|
| EXE 0x8001C288 -> 0x80021714 | paired 6 px Latin renderer (`halfwidth.asm`, phase 5) |
| ADV 0x800C94F4 -> EXE 0x80021E00 | name substitution (`names.asm`): one pass expands both names as ASCII, lines re-padded; before a two-byte glyph on an odd column the last name letter stays fullwidth |
| ADV 0x800C9148 | nop: the game's second call (navigator) |
| ADV 0x800CC298 -> EXE 0x80011E00 | speaker tag draws a converted copy of the navigator's name |
| MEMEDIT 0x800CA9E0, 0x800CAA14 -> EXE 0x80011C00 | deck rename (`deck.asm`): an ASCII name ("Deck 5") is widened for the editor, a name of letters, digits and spaces is stored back as ASCII |
| ENTRY 0x800C8630, MEMEDIT 0x800D04E8 | keyboards open on page 3 (ABC, with lower case) |
| ENTRY 0x800CE3E4, 0x800CD810 | cursor after the default names (ＲＩＤＥ 4, ＮＡＶＩ 4 letters) |

Player names stay fullwidth SJIS in RAM and saves, so old saves and the save layout are unchanged. The default
names on the name entry are fullwidth for the same reason. The save slot shows a name fullwidth.

## Movies (`movie.py`, `movie.asm`)

- STFROL.BIN is the stock Psy-Q STR player and shows 24-bit frames (display 480 halfwords wide): sprites cannot
  draw over them. Each decoded strip (16 x 240 px) is painted just before its `LoadImage` (0x800C6D40).
- Frame number: the sector header at 0x800C6E30, latched when the frame goes to the MDEC (0x800C6910).
  Index = header frame - 1, the same numbering as ffmpeg's. 1,264 emulator frames of the tutorial matched
  `fmv.paint()`, with no Japanese showing in any.
- Which movie: the end frame at 0x800D70A8 (3523 tutorial, 1933 credits).
- The overlay's 488 KB are all code and buffers and a bigger file would move every later file, so code and data
  sit in the commentary block: code 0x80012000, data 0x80012600..0x800178C0. **165 bytes are free**: a new label
  or longer subtitle needs space from the string pool (move `MOVIE_DATA` up in `movie.asm` and `phase7.py`) or
  1-bit label bitmaps.
- The credits replace every frame: black, then the lines of `credits.tsv` scrolled two rows a frame.
- The TAKARA logo after the credits is not part of the movie.
