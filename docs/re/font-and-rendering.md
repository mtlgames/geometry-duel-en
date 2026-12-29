# Font & Text Rendering Engine

## Summary (**verified** by disassembly across `SLPS_015.75` and all 10 overlays)

**100% of player-visible game text** across the EXE and all 9 text-bearing overlays is rendered by a **single shared function** in `SLPS_015.75`:

- **`0x8001c0f0` — `draw_sjis_to_vram()`** (106 callers total: `SLPS_015.75` ×6, `ADV.BIN` ×15, `ENTRY.BIN` ×30, `FIGHT.BIN` ×27, `GALLERY.BIN` ×1, `MEMEDIT.BIN` ×23, `SAVELOAD.BIN` ×1, `TITLE.BIN` ×1, `TRADE.BIN` ×1, `VERSUS.BIN` ×1; `STFROL.BIN` ×0).
- **`0x8001bec8` — `expand_1bpp_to_4bpp()`** (1 caller: `0x8001c654` inside `0x8001c0f0`).

### BIOS & Psy-Q Font Status (**verified**)
- **BIOS `Krom2RawAdd` (`B0:51`)** stub exists at `0x8005341c`, called only by Psy-Q `KanjiFnt*` (`0x8004da3c`, `0x8005194c`).
- `0x8001df44` calls `KanjiFntFlush(-1)` (`0x8004e108`) every frame, but neither `KanjiFntOpen` nor `KanjiFntPrint` is ever called anywhere in the EXE or overlays — it is an inactive SDK leftover.
- Psy-Q 8×8 ASCII **`FntPrint` (`0x8004d670`)** is called 21 times exclusively inside the dead debug function `sdebug_testdialog()` (`0x80021714`). `FntFlush` (`0x8004d354`) is called in `ADV.BIN` / `GALLERY.BIN` main loops as an empty debug overlay.
- **No player-visible text uses BIOS kanji or Psy-Q `FntPrint`.**

## Custom 11×11 1bpp Font (`SLPS_015.75` `0x800590f4`..`0x8006bccb`) (**verified**)

- **Format:** 11 rows × 2 bytes per row (big-endian 16-bit, top 11 MSBs = pixels, low 5 bits = 0) = **22 bytes per glyph**.
- **Two contiguous tables:**
  1. `0x800590f4`..`0x8005bdfb` (11,528 B = **524 glyphs**): Shift-JIS non-kanji (`0x8140`..`0x84xx`, symbols, punctuation, fullwidth digits `0x824f`..`0x8258`, fullwidth A–Z `0x8260`..`0x8279`, fullwidth a–z `0x8281`..`0x829a`, hiragana, katakana, Greek/Cyrillic/box-drawing).
  2. `0x8005bdfc`..`0x8006bccb` (65,232 B = **2,965 glyphs**): Shift-JIS Level-1 Kanji (`0x889f`..`0x9872`).

## How `0x8001c0f0` Works (**verified** from `0x8001c0f0`..`0x8001c718`)

Signature (inferred from stack/arg usage at `0x8001c0f0` and callers `ADV.BIN@0x800cc230`, `TITLE.BIN@0x800c99a8`):
```c
void draw_sjis_to_vram(
    const char *str,   // $a0
    int vram_x,        // $a1 (4bpp halfword X coord in VRAM)
    int vram_y,        // $a2 (Y coord in VRAM)
    int clut_x,        // $a3
    int clut_y,        // 0x10($sp)
    int fg_col,        // 0x14($sp) (PS1 15-bit RGB, e.g. 0x7fff white)
    int bg_col,        // 0x18($sp) (e.g. 0x8000 transparent/black)
    int cols,          // 0x1c($sp) (grid columns, e.g. 21 for ADV dialogue, 20 for TITLE menu)
    int rows,          // 0x20($sp) (grid rows, e.g. 4 for ADV dialogue, 1 for labels)
    RECT_OUT *out,     // 0x24($sp) (receives VRAM rect & CLUT coords)
    int extra_pad      // 0x28($sp) (extra halfwords per column; normally 0)
);
```

Key behaviors:
1. **Uploads a 3-entry CLUT** (`bg`, `fg`, `bg` at `clut_x, clut_y`) via `LoadImage` (`0x8004ef64`).
2. **Strictly 2 bytes per character (`0x8001c268`: `sll $v1, $s7, 1`):**
   - Reads `code = (str[2*i] << 8) | str[2*i + 1]`.
   - **`code == 0x0d0a` (`\r\n`):** fills remaining cells on the current row with blank 4bpp tiles (`0x2222`) and advances to the next row (`y += 13`).
   - **`(code & 0xff00) == 0` (NUL byte at even index):** marks EOF (`0xa8($sp) = 1`) and fills all remaining cells/rows with `0x2222`.
   - **Vanilla engine CANNOT render 1-byte ASCII!** An odd number of ASCII bytes desynchronizes the 2-byte stride completely.
3. **VRAM geometry:**
   - Each glyph is expanded by `0x8001bec8` into a 16×13 4bpp tile (4 halfwords × 13 rows = 104 B, palette index `1` = fg, `2` = bg; rows 0..10 = glyph, rows 11..12 = blank padding) and uploaded via `LoadImage` at `x = vram_x + col * (3 + extra_pad)`, `y = vram_y + row * 13`.
   - Because `3` halfwords = **12 pixels** in 4bpp, each uploaded 16-px tile overlaps the right 4 px of the previous cell, yielding a clean **12×13 px cell grid** (e.g., ADV dialogue `21 cols × 4 rows = 252×52 px` at VRAM `(0x200, 0x140)`).
   - Callers then draw that VRAM rectangle on screen as GPU textured sprites (`SPRT` / `POLY_FT4`).

## Caller Width / Typewriter Dependencies (**verified**, critical for Phase 5!)

Several callers inspect the input string length outside `0x8001c0f0`:
- **`ADV.BIN` dialogue (`0x800cc2d8`):** Calls `strlen(str)` (`0x800531ec`) to compute per-line pixel widths for the **typewriter sprite-width reveal** (`1 byte = 6 px` because `2 SJIS bytes = 12 px`!).
- **`TITLE.BIN` menu (`0x800c9a04`):** Calls `0x800c9a68(str)` and multiplies by 3 halfwords (`len * 12 px` if chars, or `len * 6 px` if bytes — verify exact unit in Phase 5) to size the rendered label sprite.
- **`ENTRY.BIN` / `MEMEDIT.BIN` name entry:** Uses fixed-stride Shift-JIS strings for the character picker grid and stores names in 26-byte RAM buffers (`0x800bf24c`, `0x800bf266`).

## Phase 5 Engine Spike Direction (notes)

Because **every text screen in the game** blits through `0x8001c0f0` into a 4bpp VRAM bitmap:
- **Option A (recommended first spike): Half-width 6px-per-byte ASCII (or proportional VWF) directly inside `0x8001c0f0`!**
  - With **1 byte = 6 px** (half-width ASCII `0x20..0x7e`, keeping 2-byte Shift-JIS support for any `>= 0x81` bytes and `\r\n`), **every byte advances 6 pixels — the EXACT same pixels-per-byte ratio as Shift-JIS (2 bytes = 12 px)**!
  - That means `ADV.BIN`'s `strlen`-based typewriter reveal and sprite sizing stay automatically synchronized without breaking, AND every box immediately holds **2× as many English characters** (42 chars × 4 lines in dialogue = 168 chars per box; 40 chars on 20-col menus; 20 chars in 21-byte DPK choices)!
  - Even better: a proportional **VWF** (averaging ~5–6 px per letter, e.g. `i`/`l` 3–4 px, `m`/`w` 7–8 px) inside `0x8001c0f0` renders into the exact same `cols*12 × rows*13` 4bpp VRAM buffer (upload one 4bpp row or tile strip per line), with only a tiny tweak if any caller clips sprite width via `strlen` (check in Phase 5!).
