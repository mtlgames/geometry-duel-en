# Containers, Compression & Media Formats

## Compression (**verified**)

**No file compression is used anywhere on the disc.** All code, scripts (`.DPK`), trigger tables (`.IFS`), images (`.TIM`), 3D models (`.TMD`/`.TOD`), and sound banks (`.VH`/`.VB`/`.SEQ`) are stored uncompressed.

## `.VDF` Archives (Virtual Disc Files) (**verified** from `VdfFatInit` `0x80028d88` & `VDFSearchFile` `0x80028e94`)

A `.VDF` file is a flat concatenation of **2048-byte sector-aligned** sub-files with no internal header. Its directory (FAT) lives in executable `.data` as two parallel structures:

1. **Master VDF list** (28-byte / `0x1c` records, terminated by `entries_ptr == 0`):
   - `+0x00` `uint32_t lba` — runtime start LBA filled by `VdfFatInit` via `CdSearchFile` + `CdPosToInt`.
   - `+0x04` `uint32_t reserved` (0)
   - `+0x08` `uint32_t entries_ptr` — pointer to `VdfFileEntry[]`.
   - `+0x0c` `char vdf_name[16]` — base filename without `.VDF;1`.
2. **Sub-file FAT (`VdfFileEntry`, 24-byte / `0x18` records, terminated by `name[0] == 0`):**
   - `+0x00` `uint32_t sector_offset` — 2048-byte sectors from start of `.VDF`.
   - `+0x04` `uint32_t byte_size` — exact payload size in bytes.
   - `+0x08` `char filename[16]` — ASCII filename (NUL-terminated).

### All 3 VDF Master Tables (**verified** against disc file sizes)

1. **`SLPS_015.75` @ `0x80086abc`** (directory `\DATA\`, initialized at `0x80022a6c`):
   - `TOD.VDF` (`0x8007b7b4`, 221 entries, EXACT), `TMD.VDF` (`0x8007cc88`, 221, EXACT), `VB.VDF` (`0x8007e15c`, 161, EXACT), `VH.VDF` (`0x8007f090`, 161, EXACT), `CMB.VDF` (`0x8007ffc4`, 163, EXACT), `TGB.VDF` (`0x80080f28`, 163, EXACT), `TMS.VDF` (`0x80081e8c`, 257 TIMs, EXACT), `MDL.VDF` (`0x800836c0`, 218, EXACT), `CAM.VDF` (`0x80084b4c`, 163, EXACT), `VHB.VDF` (`0x80085ab0`, 170, EXACT).
2. **`BIN/ADV.BIN` @ `0x800e257c`** (directory `\ADV\`):
   - `DPK.VDF` (`0x800df508`, **333 entries**: 332 `.DPK` scripts + `XLS2DPK.TXT`; FAT ends at sector 524 = 1,073,152 B; file is 1,120,256 B — sectors `524..546` are unindexed stale tail copies of older tutorial DPKs from an un-truncated build).
   - `IFS.VDF` (`0x800e145c`, **35 entries**: `TFS010.IFS`..`TFS360.IFS`, skipping `280`, EXACT).
   - `PERSON.VDF` (`0x800e17c0`, **65 entries**: `P_01.TIM`..`P_65.TIM`, 8bpp portraits, EXACT).
   - `STIM.VDF` (`0x800e1df4`, **21 entries**: `BGMAIN.TIM`, `C_01..C_16.TIM`, `MAP.TIM`, `MAPCUR.TIM`, `MAPPRE8.TIM`, `SHOPGODS.TIM`; FAT ends at 473,088 B; file is 518,144 B — 22 stale tail sectors).
   - `BACK2.VDF` (`0x800e2008`, **57 entries**: `B_01..B_34.TIM` + `B_50..B_72.TIM`, 320×240 16bpp backgrounds & tutorial slides, EXACT).
3. **`BIN/GALLERY.BIN` @ `0x800ca5f0`** (directory `\GALLERY\`, initialized at `0x800c7144`):
   - `GENGA.VDF` (`0x800c92b4`, **204 entries**: `000.TIM`..`203.TIM`, each 614,420 B = 640×480 16bpp concept art, EXACT).

### Unreferenced `.VDF` Files on Disc (**verified** by string scan across EXE & all overlays)
- `ADV/GALLERY.VDF` (1,695,744 B): holds 2 unreferenced 320×240 16bpp test room TIMs (mirrored copies); not listed in any FAT table.
- `DATA/TMSBACK.VDF` (5,193,728 B): holds 431 4bpp 128×128 TIMs (backup copy of `TMS` textures); not referenced by any binary.

**Repacking note:** If any sub-file inside a `.VDF` grows beyond its sector allocation (e.g., if `DPK.VDF` records were ever changed, though `.DPK` records are fixed 314-byte structs), update the corresponding `VdfFileEntry` (`sector_offset`, `byte_size`) in the owning binary (`SLPS_015.75`, `ADV.BIN`, or `GALLERY.BIN`).

## Concatenated `.TIM` Packs (**verified** by parser across all files)

No archive header — standard PS1 `.TIM` (`magic = 0x00000010`) files stored strictly back-to-back:
- `CHIM/CARD.DAT` (79,104 B): 4 TIMs (exact).
- `CHIM/KIOKU.DAT` (220,428 B): 18 TIMs (exact).
- `CHIM/TITLE.DAT` (234,304 B): 7 TIMs (exact).
- `CHIM/TRADE.DAT` (220,428 B): 18 TIMs (exact; same structure as `KIOKU.DAT`, differs in BG/icon palettes & `TRADE_00/01` background).
- `CHIM/VERSUS.DAT` (78,656 B): 3 TIMs (exact).
- `DATA/TIMA/F_TIMAL1.TIM` (57,450 B): 4 TIMs — **quirk verified:** TIM[3] (`off=0x62a8`, 4bpp `pw=63, ph=255`) declares `plen=32397` while actual pixel block size `12 + pw*2*ph = 32142` (`0x62a8 + 8 + 44 + 32142 = 57450 = EOF`). Preserve header `plen` or use `12 + pw*2*ph` when parsing/repacking!
- `DATA/TIMA/F_TIMAL2.TIM` (62,128 B): 2 TIMs (exact; two copies of `MENUWAKU.TIM`).
- `DATA/TIMA/F_TIMAL3.TIM` (178,880 B): 6 TIMs (exact; packs `ICON`, `P_ALL`, `LIFE`, `ICON_DA`, `Z_ALL`, `ICON_DA1`).

## Disc rebuild

`tools/build.py` verifies the dump and unpacks it in a fresh temporary folder under `work/`. Run insertion on that folder's `tree/` before `repack()`. The separate `work/disc/tree` is for analysis.

The CHIM directory at LBA 23 lists `LOGO.STR;1` at LBA 0. Its extracted bytes match the first 844 sectors' user data exactly, including the ISO volume descriptor. Allocating a new file for it would move other files. dumpsxiso 2.30 puts this entry outside `<directory_tree>`, so mkpsxiso drops it. This accounts for the only sector difference on an unedited rebuild.

`restore_logo_entry()` checks that the header and directory match the original with precisely that 58-byte record removed and the tail zero-padded. Only then does it restore the original raw sector including EDC/ECC. Keep CHIM file lengths and LBAs fixed. A future directory change needs a new record insertion and EDC/ECC calculation.

## `.STR` FMVs & `.XA` Audio (**verified** via sector analysis & `ffprobe`)

| File | Size | Sector Size | Approx. Duration | Video | Audio | Contents |
|---|---:|---:|---:|---|---|---|
| `CHIM/LOGO.STR` | 1.7 MB | 2048 B (`data`) | — | — | — | Alias of LBAs 0–843 |
| `CHIM/OP.STR` | 21.1 MB | 2336 B (`mixed`) | ~60.3 s (904 fr) | 320×240 MDEC | 37.8 kHz mono XA | Anime opening movie |
| `CHIM/STAFF.STR` | 45.2 MB | 2336 B (`mixed`) | ~129.1 s (1936 fr) | 320×240 MDEC | 37.8 kHz mono XA | White-on-black scrolling Japanese/English credits |
| `CHIM/TUTO.STR` | 82.4 MB | 2336 B (`mixed`) | ~235.2 s (3526 fr) | 320×240 MDEC | 37.8 kHz mono XA | Voiced gameplay tutorial with burned-in Japanese callout graphics |
| `ADV/INTER.XA` | 82.0 MB | 2336 B (`mixed`) | — | none | XA ADPCM | Interleaved voice tracks for `ADV.BIN` story scenes |
