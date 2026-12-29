# Geometry Duel (SLPS-01575) Save File & Memory Card Layout

Verified from `BIN/SAVELOAD.BIN` (`0x800c8fc0`..`0x800c9d74`).

## 1. PS1 Memory Card File

- **Filename:** `BISLPS-01575GMD-DATA` (20 chars + NUL)
- **Size:** `0x8000` bytes (32,768 bytes = **4 blocks** on a 128 KB `.mcd`)
- **PS1 `SC` Header (`0x0000..0x01ff`, 512 bytes):**
  - `0x0000`: `'S','C'`, `0x13` (3-frame animated icon), `0x04` (4 blocks)
  - `0x0004..0x0043`: Shift-JIS title (`ＧＥＯＭＥＴＲＹ　ＤＵＥＬ　ＧＡＭＥ　ＤＡＴＡ...`)
  - `0x0060..0x007f`: 16-color 15-bit CLUT
  - `0x0080..0x01ff`: 3 × 128-byte 4bpp 16×16 icon frames

## 2. Three-Slot Container Inside `BISLPS-01575GMD-DATA`

Verified from `SAVELOAD.BIN@0x800c93e8..0x800c9440`:

| File Offset | Size | Contents |
|---|---:|---|
| `0x0000..0x01ff` | `0x0200` (512 B) | PS1 `SC` save header & icons |
| `0x0200..0x021c` | `0x001d` (29 B) | Slot 0 header (`hero_name[25]`, `total_gms_be16` @ `+0x19`, `occupied` @ `+0x1b`, pad @ `+0x1c`) |
| `0x021d..0x0239` | `0x001d` (29 B) | Slot 1 header |
| `0x023a..0x0256` | `0x001d` (29 B) | Slot 2 header |
| `0x0257..0x2a14` | `0x27be` (10,174 B) | Slot 0 payload (`0x0000..0x27ba` data + `sum_u8` @ `+0x27bc` + `xor_u8` @ `+0x27bd`) |
| `0x2a15..0x51d2` | `0x27be` (10,174 B) | Slot 1 payload |
| `0x51d3..0x7990` | `0x27be` (10,174 B) | Slot 2 payload |
| `0x7991..0x7fff` | `0x066f` (1,647 B) | Unused trailing padding |

### Slot Header (`0x1d` = 29 bytes)
- `+0x00..0x18` (25 bytes): Hero name in Shift-JIS padded with fullwidth spaces (`\x81\x40`), or `'シナリオ開始前データ　　　'` when `adv_init == 0`.
- `+0x19..0x1a` (big-endian `uint16`): Total owned GM count = `sum(u16[0x800bf0b0 + i*2] for i in range(204))` (`SAVELOAD.BIN@0x800c98bc..0x800c98f4`).
- `+0x1b` (`uint8`): `1` = occupied slot, `0` = empty slot.
- `+0x1c` (`uint8`): unused (`0`).

### Slot Checksums (`SAVELOAD.BIN@0x800c9680..0x800c96bc`, `0x800c9d20`, `0x800c9d4c`)
Over `payload[0x0000 .. 0x27bb)` (10,171 bytes):
- `payload[0x27bc]` = `sum(payload[0:0x27bb]) & 0xFF` (`0x800c9d4c`)
- `payload[0x27bd]` = `xor_all(payload[0:0x27bb]) & 0xFF` (`0x800c9d20`)

## 3. Sixteen Serialized RAM Chunks Inside Each Slot Payload

Verified from `SAVELOAD.BIN@0x800cb040` (RAM addresses) & `0x800cb080` (cumulative end offsets):

| # | Payload Range | Length | RAM Range | Contents |
|---:|---|---:|---|---|
| 0 | `0x0000..0x01d8` | `0x01d8` (472 B) | `0x800bf0a8..0x800bf280` | Player struct: `+0x00` HP (`u16`), `+0x02` memory (`u16`), `+0x04` money (`u32`), `+0x08..0x19f` `gm[204]` (`u16` counts), `+0x1a0..0x1a3` flags, `+0x1a4` hero name (26 B), `+0x1be` navi name (26 B) |
| 1 | `0x01d8..0x01f8` | `0x0020` (32 B) | `0x800baf40..0x800baf60` | ADV state: `+0x00` chapter (`u32`, 0..34), `+0x04` clear_cnt (`u16`), `+0x07` DPK name (`char[9]`), `+0x10` fight_no (`u16`), `+0x12` place_id (`u16`), `+0x14` events_rem (`u16`), `+0x16` dpk_flag (`u8`), `+0x18` adv_mode (`u32`), `+0x1c` bgm/bg (`u32`) |
| 2 | `0x01f8..0x03f0` | `0x01f8` (504 B) | `0x800c29a8..0x800c2ba0` | Active chapter trigger/link list |
| 3 | `0x03f0..0x0ee4` | `0x0af4` (2,804 B) | `0x800c1e98..0x800c298c` | Chapter IFS state table |
| 4 | `0x0ee4..0x171c` | `0x0838` (2,104 B) | `0x800c4e20..0x800c5658` | Story event/place history flags |
| 5 | `0x171c..0x1884` | `0x0168` (360 B) | `0x800baf60..0x800bb0c8` | Opponent fight result records |
| 6 | `0x1884..0x1890` | `0x000c` (12 B) | `0x800bf288..0x800bf294` | Fight result list header |
| 7 | `0x1890..0x18a0` | `0x0010` (16 B) | `0x800c1e80..0x800c1e90` | IFS table header 2 |
| 8 | `0x18a0..0x1bc0` | `0x0320` (800 B) | `0x800bc670..0x800bc990` | IFS link buffer 2 |
| 9 | `0x1bc0..0x1bd0` | `0x0010` (16 B) | `0x800c2ba8..0x800c2bb8` | IFS table header 1 |
| 10 | `0x1bd0..0x1f86` | `0x03b6` (950 B) | `0x800bff00..0x800c02b6` | IFS link buffer 1 |
| 11 | `0x1f86..0x1f8a` | `0x0004` (4 B) | `0x8006bfd8..0x8006bfdc` | `adv_inited` flag (`0` = pre-scenario, `1` = active scenario) |
| 12 | `0x1f8a..0x2746` | `0x07bc` (1,980 B) | `0x800bb0c8..0x800bb884` | 5 decks × 99 slots × `{gm_id: u16, count: u16}` |
| 13 | `0x2746..0x2748` | `0x0002` (2 B) | `0x800c2e40..0x800c2e42` | Active deck index (`0..4`, `u16`) |
| 14 | `0x2748..0x27b6` | `0x006e` (110 B) | `0x800bda58..0x800bdac6` | 5 deck names × 22 bytes (NUL-terminated Shift-JIS) |
| 15 | `0x27b6..0x27b8` | `0x0002` (2 B) | `0x800c3616..0x800c3618` | Global option/flag (`u16`) |
