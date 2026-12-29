# Insertion (phase 7)

`tools/build.py` unpacks the original, runs `insert.apply(tree)` then `gfx.apply(tree)`, and repacks.
`tools/phase7.py` proves the result: every string on the built disc, no write outside the listed ranges.

## Text (`tools/insert.py`)

- Lines are padded to even length (the renderer reads pairs). A two-byte letter starts on an even byte.
- A line that fills the renderer's rows (dialogue 42, skill effects 20) has no CRLF: it breaks by itself.
- A line whose Japanese starts with fullwidth spaces keeps that visual centre.
- A string too long for its slot moves to 0x8001034C..0x80012000 and its pointer words are rewritten. All 164 were
  reached by pointer words only: no `lui`/`addiu` pair loads any of them.
- Card commentaries (D10) are gone from the disc: that whole block is ours.

## Engine patches

| Where | What |
|---|---|
| EXE 0x8001C288 -> 0x80021714 | paired 6 px Latin renderer (`halfwidth.asm`, phase 5) |
| ADV 0x800C94F4 -> EXE 0x80021E00 | name substitution (`names.asm`): names are drawn as ASCII, lines re-padded |
| ADV 0x800CC298 | speaker tag draws a converted copy of the navigator's name |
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
