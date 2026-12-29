# Text Encoding, Control Codes, Scripts & Pointer Tables

## Encoding & Control Codes (**verified**)

- **Encoding:** Standard uncompressed Shift-JIS (`CP932`).
- **Line break:** `\r\n` (`0x0d 0x0a`), handled natively by `0x8001c0f0`.
- **String terminator:** `0x00` (must sit on a 2-byte boundary in the vanilla engine; if switching to 1-byte ASCII in Phase 5, standard NUL-terminated).
- **Dynamic placeholders (`ADV.BIN` `0x800c9128`..`0x800c9150`, verified):**
  - **`※` (`0x81 0xa6`)** — substituted with the **hero's name** from RAM `0x800bf24c` (26-byte buffer, default `ライド`). Appears 17 times in `DPK.VDF`.
  - **`＃` (`0x81 0x94`)** — substituted with the **navigator's name** from RAM `0x800bf266` (26-byte buffer, default `ナビ`). Appears 5 times in `DPK.VDF`.
- **Printf/format strings:** Only in debug `printf`/`FntPrint` strings (`%s`, `%d`, `%2d`) and system messages. No ASCII percent in extracted text.
- **Fullwidth digits (`0x824f`..`0x8258`):** `SLPS_015.75@0x8006c7bd` holds `'０１２３４５６７８９'` for runtime number rendering — keep compatible with the font renderer!

## 1. Story Script: `ADV/DPK.VDF` (**verified** across all 332 `.DPK` files)

- **FAT location:** `BIN/ADV.BIN` @ `0x800df508` (333 entries: **332 `.DPK` files** + 1 dev readme `XLS2DPK.TXT`).
- **Unindexed tail:** Sectors `524..546` (47,104 B) past `XLS2DPK.TXT` are stale unreferenced copies of old tutorial DPKs — do not extract or translate.
- **Exact binary layout of every `.DPK` file (`332/332` match `(size - 36) % 314 == 0`):**
  - **Header (36 bytes, `0x00..0x23`):**
    - `+0x00..0x18` (25 bytes): Optional NUL-terminated Shift-JIS event/news title (non-empty in 5 files: `01001S`, `16001H`, `16001S`, `21001H`, `29001S`). `21001H` uses all 24 payload bytes. Byte 24 is zero in all 332 headers.
    - `+0x19..0x23` (11 bytes): Scene metadata / flags.
  - **Records (`N × 314` bytes = `0x13a` bytes each; **2,017 records total**, ~52k JP chars):**
    - `+0x00..0x03`: Speaker/voice/display metadata.
    - `+0x04..0xcb` (**200 bytes** including NUL, JP max = 166 bytes): Shift-JIS dialogue text (uses `\r\n`, `※`, `＃`). 1,958 nonempty, 59 empty.
    - `+0xcc..0xd4`: Link field. 134 records have nonzero IDs here, including tutorial IDs like `tu_8...`. Preserve even on empty records.
    - `+0xd5..0xd7`: Next record / control flags.
    - `+0xd8..0xec` (**21 bytes**): Choice 1 label (NUL-terminated Shift-JIS; JP max = 16 B).
    - `+0xed..0x101` (**21 bytes**): Choice 2 label (NUL-terminated Shift-JIS; JP max = 14 B).
    - `+0x102..0x116` (**21 bytes**): Choice 3 label (NUL-terminated Shift-JIS; JP max = 10 B; used in 5 records).
    - `+0x117..0x139`: Branch targets, flags, portrait/BGM/event opcodes.
  - Total choice labels across all 332 `.DPK` files: **49 choices**.
- **Dialogue box size (`ADV.BIN@0x800cc230`, verified):** `21 cols × 4 rows` (252×52 px in VRAM). Speaker name tag: `21 cols × 1 row`.

### Story order (**verified** from the trigger records in `ADV/IFS.VDF` and the record links at `+0xcc`)
- `IFS.VDF`: one 2,048-byte sector per day, 56-byte records from byte 1, script id first (`01001h`). They start H, S, R
  and T scripts by place. W, L and K never appear there: records link to them.
- A record link is a script id, or a duel number whose result picks W or L. The plain pattern is
  setup -> duel -> W or L -> K (K after either result). T is the line on a later visit, or the retry offer after a loss.
- Exceptions: `36009S` and `36009T` -> `36009K` -> duel 220 -> `36009W`/`L`; W goes on to duel 230 -> `36109W`/`L` (the two endings).
  `27014S` and `27014T` ask whether to watch Izuru's match and link to 410; `27014K` links to 420. That 410 leads to
  `27014K` and 420 to `27114K` is read from the dialogue, not from a link. In `A0`/`B0`/`C0`, T is the challenge
  and comes first. `tools/batches.py` (`ORDER`, `EVENTS`, `ARCADE`) writes the chapters for the story pass in this order.

## 2. Main Executable: `SLPS_015.75` (**verified**)

| Region (RAM) | Strings | Storage Format | Contents |
|---|---:|---|---|
| `0x80010000`..`0x8001a57d` | ~554 (~19k chars) | NUL-terminated Shift-JIS in `.rodata` (referenced by 32-bit pointers & `lui`/`addiu`) | Default deck names (`デッキ1`..`5`), all 204 GM/card names, attack/skill names, skill descriptions, card flavor text, help/control strings, battle messages (plus debug `printf` strings at tail `0x80019c00`..`0x8001a57d` — exclude debug/file-path strings during extraction!) |
| `0x8001b054`..`0x8001b075` | 1 | `.rodata` | Fullwidth hex table `０１２３４５６７８９ＡＢＣＤＥＦ` (Psy-Q `KanjiFnt`) — data, do not translate |
| `0x8006c658`..`0x8006caf4` | 38 | **Fixed-width inline strings in `.data`** (0 pointers — indexed by stride or direct address!) | Battle/options UI labels (`フェイズ　終了`, `ＢＧＭ`, `振　動`, `ＰＬＡＹＥＲ１/２`, `ＧＩＶＥ　ＵＰ？`, `ＹＥＳ／ＮＯ`, `使用不可`, `使用可`, `消滅しました`, `ダメージを受けました`, `ＭＯＴＩＯＮ`, `ＯＦＦ／ＯＮ`, `ＧＭ選択`, `攻撃目標選択`, `攻撃`, `防御`, `自爆`, `自己修復`, `回復`) + `0x8006c7bd` fullwidth digits `０１２３４５６７８９` (**do not alter digits**) |

### Verified 32-bit Pointer Tables in `SLPS_015.75` `.data`
- **`0x8006c004`..`0x8006c328`** (201/204 pointers, stride 4): GM/card flavor descriptions.
- **`0x8006cb04`..`0x8006db60`** (766 pointers): 204 GM/card name pointers, then 281 12-byte structures from `0x8006ce34` with skill name at +4 and effect at +8.
- **`0x80074b9c`..`0x80074c30`** (37 pointers, stride 4): Help / controls screen strings.
- *(Non-text pointer tables to keep untouched: `0x80059070` overlay table, `0x8006bcd0` BGM names, `0x8006c398` TIM/SEQ paths, `0x8007aa6c` extensions, `0x8007b7b4`..`0x80086abc` VDF FATs.)*

## 3. Overlays: `BIN/*.BIN` (**verified**, all loaded at `0x800c6690`)

| Overlay | Text Region(s) (RAM) | Strings | Chars | Ref Format | Contents & Notes |
|---|---|---:|---:|---|---|
| `ADV.BIN` | `0x800c688a`..`0x800c7dea` (`.rodata`) | 127 | ~1,200 | 32-bit ptrs (incl. speaker table `0x800db9dc`, stride 16) + `lui`/`addiu` | Character speaker names, location names, shop UI, default names (`ライド`, `ナビ`), plus debug `printf` strings (exclude debug) |
| `ADV.BIN` | `0x800dc597`..`0x800def19` (`.data`) | 54 | ~900 | **Fixed-width inline structs** (0 ptrs) | Shop packs/items (name, description, shopkeeper lines) |
| `ENTRY.BIN` | `0x800c66b8`..`0x800c83bb` (`.rodata`), `0x800ce3b0`..`0x800ce3df` (`.data`) | 14 | 3,676 | `lui`/`addiu` + ptrs; fixed 25-B buffers in `.data` | Name-entry prompts, tab labels (`ひらがな カタカナ 漢字 英数 記号`), character-picker grids, default hero (`0x800ce3b0` `ライド`) & navigator (`0x800ce3c9` `ナビ`) names |
| `FIGHT.BIN` | `0x800c69e8`..`0x800c6dd3` (`.rodata`) | 32 | 452 | 32-bit ptrs + `lui`/`addiu` | Battle help/error/status messages |
| `GALLERY.BIN` | `0x800c6718`..`0x800c674f` (`.rodata`) | 1 | 29 | `lui`/`addiu` | Gallery exit prompt (`終了してもよろしいですか？　ＹＥＳ　ＮＯ`) |
| `MEMEDIT.BIN` | `0x800c6690`..`0x800c86f7` (`.rodata`) | 50 | 3,999 | 32-bit ptrs + `lui`/`addiu` | Deck editor UI, sort menus, error/confirm dialogs, **second name-entry keyboard** for deck renaming |
| `SAVELOAD.BIN` | `0x800c66a8`..`0x800c6bdf` (`.rodata`) | 40 | 550 | 32-bit ptrs + `lui`/`addiu` | Save/load prompts, memory-card messages, save-file Shift-JIS title (`みそでんがくともやしいため` / `シナリオ開始前データ`) |
| `STFROL.BIN` | *(none)* | 0 | 0 | — | Plays `TUTO.STR` and `STAFF.STR` only |
| `TITLE.BIN` | `0x800c66a4`..`0x800c678d` (`.rodata`) | 13 | 90 | 32-bit ptrs + `lui`/`addiu` | Main menu items (`シナリオモード`, `バーサスモード`, etc.), New Game/Continue, confirm overwrite |
| `TRADE.BIN` | `0x800c66a4`..`0x800c6db1` (`.rodata`) | 45 | 601 | 32-bit ptrs + `lui`/`addiu` | 2-card trading prompts & memory-card errors (duplicates several `SAVELOAD.BIN` strings) |
| `VERSUS.BIN` | `0x800c66a4`..`0x800c6c81` (`.rodata`) | 37 | 474 | 32-bit ptrs + `lui`/`addiu` | 2P Versus mode setup & memory-card prompts |

### Phase 4 extraction

`python -X utf8 tools/extract.py --out work/redump` checks the original hash, unpacks to a temporary directory and writes only new files. Default output is `script/`, target field `--lang en`. The checked-in JSON is authoritative once editing begins. The phase test re-extracts independently of `work/disc` and compares the original fields while allowing translation edits.

- 342 UTF-8 JSON arrays hold 2,998 entries (162,969 payload bytes). 2,953 are translation candidates and 45 are marked `data`. They include both keyboards' glyph lists, numeric templates, blank buffers and the BIOS save title. Keep data entries out of generic marker substitution. Adapt the input grids with the name-entry code.
- Each binary has its own file, `EXE.json` for `SLPS_015.75` and `<stem>.json` for `BIN/<stem>.BIN`. IDs include the virtual address. `offset` and optional `ptr` values are **byte offsets from file start**, including the EXE's 2048-byte header. `ptr` lists direct same-file 32-bit references. For relocation also check MIPS loads and index arithmetic. A pool scan found no interior targets from pointer tables or nearby LUI/address pairs. Apparent unaligned hits in instructions and the font, and the EXE load address in the header, are excluded.
- `dpk/<scene>.json` uses absolute `ADV/DPK.VDF` offsets. IDs match the viewer's zero-based record numbers, with `_c1` through `_c3` for choices and `_title` for news headers. Speaker labels come from `ADV` table +12, indexed by record byte 0. Each physical copy has a distinct ID.
- `max` is the in-place payload budget in bytes, excluding one NUL. For ordinary C strings use only the original payload. Treat alignment bytes as reserved (some are separately referenced empty strings). For fixed fields zero-pad the remainder. The original renderer needs complete pairs. `box` is a provisional display group pending phase 5 measurements.
- `tools/extract.py` constructs the `tbl.py` codec from CP932. Keep `{br}` for CRLF, `{hero}` and `{navi}` for the two dialogue substitutions. All characters decode without hex escapes. Preserve single-byte spaces (including four before line breaks in `TU_820`), fullwidth spaces and the five ASCII spaces at `0x80019bf4`, the 37th help pointer target.
- The precise pool whitelist is `POOLS` in the extractor. The original recon counts above were scan estimates. The EXE has 572 rows including 38 inline fields, ADV 174 including 27 shop records at `0x800dc590` (398-byte stride, +7 name, +228 description). The ADV diagnostic at `0x800c7a60` goes to printf at `0x8005326c`. The digit formatter at `0x800d300c` builds fullwidth zero and overflow Ｅ with instruction immediates. Keep those glyphs working after the engine change.
- Whole-binary kana and known-name sweeps cover the executable, every overlay and live DPK sectors. Uncovered kana runs were diagnostics and two glyph index tables. The archive sweep found pixel patterns in image assets. Graphics and FMVs have their own survey in `graphics.md`. Marker testing still needs to check dynamically assembled messages and whether sample slot labels are visible.
- **Search all copies:** Default names (`ライド`, `ナビ`) appear in both `ENTRY.BIN` and `ADV.BIN`; memory-card prompts appear in `SAVELOAD.BIN`, `TRADE.BIN`, and `VERSUS.BIN`; name-entry keyboards appear in both `ENTRY.BIN` and `MEMEDIT.BIN`.
- **Save-file headers:** `SAVELOAD.BIN@0x800c9010` takes the title from `0x800c6b00` and copies 64 bytes to `SC+4`. Confirmed against `work/saves/base.mcd@0x2004`. It already says GEOMETRY DUEL GAME DATA in fullwidth Latin, padded with nine fullwidth spaces. The ASCII save ID `BISLPS-01575GMD-DATA` stays outside the script. The food-themed labels are menu buffers. Check those plus the fixed 40-byte slot copies (`SAVELOAD@0x800c9510`, `TRADE@0x800c9ec4`, `VERSUS@0x800c8d70`) in the marker build.
- **No text in `ADV/IFS.VDF`:** `IFS.VDF` holds binary event-trigger records referencing `.DPK` IDs (`01001h`, etc.); stray ASCII (`COMPUTERNAME`, `NUMBER_OF_PROCESSORS`) is uninitialized Windows NT padding from the dev tool.
- **No text in `DATA/*.VDF`, `CHIM/*.DAT`, `ADV/PERSON.VDF`, `ADV/BACK2.VDF`:** Binary 3D/audio/image data only (any Shift-JIS scan hits are image pixel noise).
