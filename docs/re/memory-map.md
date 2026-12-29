# Memory Map, Executable & Overlays

## Disc & Boot Header (**verified** from `work/disc/tree/SYSTEM.CNF` and `SLPS_015.75` header)

- **Product ID:** `SLPS-01575` (`SLPS_015.75`, 532,480 bytes; ISO volume `SLPS-01575`, `TAKARA CO.,LTD`, `1998-09-23`).
- **`SYSTEM.CNF`:** `BOOT = cdrom:\SLPS_015.75;1`, `TCB = 4`, `EVENT = 16`, `STACK = 801fff00`.
- **PS-X EXE header (`SLPS_015.75`, 0x800-byte header):**
  - `pc0 = 0x8001d44c`, `gp0 = 0x0` (set at runtime to `0x80091694` at `0x8001d4cc`), `sp = 0x801ffff0`.
  - Load range (`t_addr`..`t_addr+t_size`): **`0x80010000`..`0x80091800`** (`0x81800` bytes = file offset `0x800`..`0x82000`).
  - Region string: `Sony Computer Entertainment Inc. for Japan area`.
  - For `armips`: `.open "SLPS_015.75", 0x8000F800` (RAM address of file offset 0).

## `SLPS_015.75` Internal Layout (**verified** by disassembly & section scan)

| RAM Range | File Offset | Contents |
|---|---|---|
| `0x80010000`..`0x8001b57b` | `0x00800`..`0x0bd7b` | `.rodata`: Shift-JIS strings (card names/flavor/skills/help), file paths, Psy-Q SDK strings |
| `0x8001b57c`..`0x8005900b` | `0x0bd7c`..`0x4980b` | `.text`: `main()` (`0x8001b57c`), custom font renderer (`0x8001bec8`/`0x8001c0f0`), game engine, Psy-Q SDK, BIOS stubs (`0x80052edc`..`0x80055f80`) |
| `0x8005900c`..`0x800590f3` | `0x4980c`..`0x498f3` | Engine tables incl. **overlay dispatch table** at `0x80059070` |
| `0x800590f4`..`0x8006bccb` | `0x498f4`..`0x5c4cb` | **Custom 11×11 1bpp bitmap font** (76,760 bytes = 3,489 glyphs × 22 B) |
| `0x8006bccc`..`0x80091688` | `0x5c4cc`..`0x81e88` | `.data`: pointer tables, fixed-width UI strings (`0x8006c658`..`0x8006caf4`), GM/card DB (`0x80071d64`), `DATA/*.VDF` FAT tables (`0x8007b7b4`..`0x80086abc`), trig/math tables |
| `0x80091698`..`0x800c668f` | *(not in file)* | `.bss`: zeroed by startup loop at `0x8001d44c`..`0x8001d46c` (`$gp = 0x80091694`). Holds global state (`0x800bf0a8`), hero/navigator names (`0x800bf24c`/`0x800bf266`), VDF FAT pointer (`0x800a7048`). |
| `0x800c6690`..`0x800c6690+ovl_sz` | *(loaded from disc)* | **Active overlay** (`BIN/*.BIN`), loaded by `0x8001c760` |
| `0x800c6690+ovl_sz`..`~0x801fxxxx` | *(runtime)* | Dynamic `sHeap` (`sHeap_init` at `0x800280f0`) + Psy-Q heap (`InitHeap` at `0x8001d4d8`) + stack (`sp` top `0x801ffff0`, reserve `*(0x8006bfbc) = 0x80000` in crt0) |

## Overlay System (`BIN/*.BIN`) (**verified** from `main()` `0x8001b638`..`0x8001b69c`)

All 10 overlays load to the **same base address** stored at `*(0x80010128) = 0x800c6690`.
`main()` loops forever over the 12-byte-entry dispatch table at **`0x80059070`**: `{const char *path, void (*entry)(void), uint32_t loaded_size}`.
Current overlay index is stored at **`0x8006bfc0`** (`-0x4040($s4)` where `$s4=0x80070000`); previous index at **`0x8006bfc4`**.
Each overlay returns the next overlay index in `$v0` (`0x63` = soft reset via `0x8001b6c4`).

| Idx | File | Size (hex) | Entry Point | Approx `.text` Range | Non-zero End (`.bss` start) | Role |
|---:|---|---:|---:|---|---|---|
| 0 | `BIN/TITLE.BIN` | `0x0c1660` (792 KB) | `0x800c69dc` | `0x800c6b1c`..`0x800c9ad4` | `0x80136bc0` | Logos, OP FMV, title & main menu |
| 1 | `BIN/ENTRY.BIN` | `0x034980` (215 KB) | `0x800c8628` | `0x800c85e0`..`0x800ce3c8` | `0x800ce470` | Hero & navigator name entry |
| 2 | `BIN/ADV.BIN` | `0x0261ac` (156 KB) | `0x800c7e2c` | `0x800c8458`..`0x800d89d0` | `0x800e2637` | Adventure/story scenes, map, shop, DPK/IFS engine |
| 3 | `BIN/FIGHT.BIN` | `0x054de8` (348 KB) | `0x800c6ebc` | `0x800c72ec`..`0x800eaae4` | `0x800f0b88` | 3D isometric tactical card battle |
| 4 | `BIN/MEMEDIT.BIN` | `0x04e160` (320 KB) | `0x800c8710` | `0x800c8864`..`0x800d4900` | `0x800e38e0` | Deck/memory cartridge editor + deck rename |
| 5 | `BIN/SAVELOAD.BIN` | `0x04a7c4` (305 KB) | `0x800c6d00` | `0x800c6e78`..`0x800cb038` | `0x800d2340` | Memory card save/load |
| 6 | `BIN/TRADE.BIN` | `0x03f040` (258 KB) | `0x800c6cac` | `0x800c6e68`..`0x800cf744` | `0x801033b8` | 2-card GM trading |
| 7 | `BIN/GALLERY.BIN` | `0x00a0a0` (41 KB) | `0x800c6fb8` | `0x800c67b0`..`0x800c9274` | `0x800ca629` | GM 3D/concept-art gallery |
| 8 | `BIN/VERSUS.BIN` | `0x01ab4e` (109 KB) | `0x800c6b50` | `0x800c6efc`..`0x800cc64c` | `0x800e110d` | 2P Versus mode setup |
| 9 | `BIN/STFROL.BIN` | `0x077434` (489 KB) | `0x800c6730` | `0x800c6790`..`0x800c7064` | `0x8012cac0` | `TUTO.STR` & `STAFF.STR` FMV player |

Every overlay follows the same section order: `.rodata` (at `0x800c6690`) → `.text` → `.data` → `.bss` (zero-filled tail stored in the `.BIN` file).

**Important (`verified` from `sHeap_init` `0x800280f0`):**
- Do **not** overwrite the trailing zero `.bss` inside a `.BIN` file — those are live zero-initialized globals!
- Instead, **`sHeap_init(ctx, 1)`** computes the dynamic heap start as `0x800c6690 + overlay_table[cur].loaded_size`, where `loaded_size` is the exact file size read from ISO9660 (`main()` `0x8001b674`). Therefore, **appending new string pools or hook code past the original end of any `BIN/*.BIN` file** is automatically respected by both the loader and `sHeap_init` (verify heap headroom in Phase 5, especially on `TITLE.BIN` which ends at `0x80187cf0`).

## Free Space Candidates (to verify with trap/watch before use in Phase 5)

1. **Dead debug function `sdebug_testdialog()` (`SLPS_015.75` `0x80021714`..`~0x8002224c`, ~2.8 KB):** **verified** 0 callers and 0 pointers across `SLPS_015.75` and all 10 overlays. Ideal for a compact VWF/half-width hook in `SLPS_015.75`.
2. **Dead Psy-Q `KanjiFnt*` code (`0x8004da3c`..`0x8004e500` / `0x8005194c`..`0x80052054`):** `KanjiFntOpen`/`KanjiFntPrint` are never called; `0x8001df44` calls `KanjiFntFlush(-1)` which returns immediately. (**guess** until verified with execution watch in Phase 5.)
3. **Level-1 Kanji 1bpp font table (`SLPS_015.75` `0x8005bdfc`..`0x8006bccb`, 65,232 bytes = 63.7 KB):** Once English text replaces Japanese kanji, unused kanji glyph slots become a massive resident code/font/string pool inside `SLPS_015.75` (keep ASCII/symbols and any glyphs needed by name entry or legacy saves).
4. **Zero-run candidates in `SLPS_015.75` `.data`** (unverified — may be zero-initialized live buffers; prove with write watch before touching): `0x8006db60..0x8006dfec` (1,164 B), `0x800888a4..0x80088cc4` (1,056 B), `0x80089279..0x8008a2e4` (4,203 B).
5. **Overlay tail append:** Any `BIN/*.BIN` can append relocated English strings after its original EOF (subject to RAM headroom before stack).
