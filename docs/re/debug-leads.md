# Debug Tool & Scene-Warp Leads (for Phase 2)

## 1. Top-Level Overlay Dispatch (**verified** from `SLPS_015.75` `main()` `0x8001b638`..`0x8001b69c`)

`main()` is a single flat dispatch loop over `overlay_table` at **`0x80059070`**:
- **Current overlay index:** `*(uint32_t *)0x8006bfc0` (`0`=TITLE, `1`=ENTRY, `2`=ADV, `3`=FIGHT, `4`=MEMEDIT, `5`=SAVELOAD, `6`=TRADE, `7`=GALLERY, `8`=VERSUS, `9`=STFROL).
- **Previous overlay index:** `*(uint32_t *)0x8006bfc4`.
- Every overlay returns the next overlay index in `$v0` (`0x63` = soft reset).
- **Warp implication:** From a cold boot, a Lua hook at `0x8001b640` (or right before `jal 0x8001c760`) can jump straight into **any of the 10 modules** (`TITLE`, `ENTRY`, `ADV`, `FIGHT`, `MEMEDIT`, `SAVELOAD`, `TRADE`, `GALLERY`, `VERSUS`, `STFROL`) in < 1 second, skipping logos and `OP.STR`!

## 2. Global Scenario / Save State Struct (**verified** from `SLPS_015.75@0x8001b6f0`, `ADV.BIN@0x800c7fb0`, `SAVELOAD.BIN@0x800c98bc`)

- **Base address:** **`0x800bf0a8`** (`0x800c0000 - 0xf58`, inside `SLPS_015.75` `.bss` — persists across all overlay loads!).
- **Hero name buffer:** **`0x800bf24c`** (`+0x1a4` from `0x800bf0a8`, 26 bytes, Shift-JIS, replaces `※`).
- **Navigator name buffer:** **`0x800bf266`** (`+0x1be` from `0x800bf0a8`, 26 bytes, Shift-JIS, replaces `＃`).
- **ADV init flag:** `*(uint32_t *)0x8006bfd8` (`0x80070000 - 0x4028`, checked at `ADV.BIN@0x800c7f90`: `0` runs initial scenario setup `0x8001b750`/`0x800c8798`/`0x800c8c50`).
- **Next step in Phase 2:** Map the exact fields of `0x800bf0a8` (chapter/IFS index, money, owned GMs, deck list, event flags, fight ID) by disassembling `0x8001b6c4`, `ADV.BIN@0x800c8c50`, and `SAVELOAD.BIN@0x800c98bc`.

## 3. Story Chapters & Scripts (`ADV/IFS.VDF` & `ADV/DPK.VDF`) (**verified**)

- **35 chapter/stage trigger files** in `ADV/IFS.VDF`: `TFS010.IFS` .. `TFS360.IFS` (skipping `280`).
- **332 dialogue scripts** in `ADV/DPK.VDF`:
  - Prefixes `01..36` (story chapters), `99` (ending/post-game — verify), `A0`, `B0`, `C0` (sub-events/tournaments), `TU` (`TU_800..TU_910` in-game interactive tutorial).
  - Suffixes (`H`, `S`, `T`, `W`, `L`, `R`, `K`, `A`, `N`, `X`) correspond to event types (Home/Hint, Start, Talk, Win, Lose, Retry, etc. — verify in `ADV.BIN`).
- **Direct string/dialogue viewer (`Phase 2` requirement):**
  - `ADV.BIN@0x800cc1c8` renders any dialogue string + speaker ID directly via `0x8001c0f0(str, 0x200, 0x140, ..., cols=21, rows=4)`.
  - Even simpler: a Lua warp/viewer hook in `ADV.BIN` can load any `.DPK` by filename/index or feed any string ID directly to `0x800cc1c8` to display it inside the game's real dialogue box!

## 4. Leftover Debug Code Found (**verified**)

- **`SLPS_015.75@0x80021714` (`sdebug_testdialog()`):** Unreferenced developer test harness printing `sdebug_testdialog()`, `link = %d : %s -> %s`, `fightres:%s`, `money = %d`, `memory = %d`, `GM[%d]=%2d`, `win -> %s(push start)`, `lose -> %s(push select)`, `place[%2d]`, `Fight[%2d]` via Psy-Q `FntPrint` (`0x8004d670`). Useful as a reference map for reading the exact offsets of `money`, `memory`, `GM[]`, `place[]`, `Fight[]` inside `0x800bf0a8` during Phase 2!
- **`ADV.BIN@0x800c7f80`:** Prints `"hello adv:Debug mode on"` unconditionally to stdout (`printf`) on overlay entry; not an interactive debug menu by itself (check nearby `0x800c7fe0..0x800c8400` in Phase 2 for any debug pad shortcuts).
- **`SLPS_015.75@0x80019ca0`..`0x80019d10`:** Link-type names (`LINK_MOVE`, `LINK_DIALOG`, `LINK_HOME`, `LINK_FIGHT`, `LINK_SHOP`, `LINK_CENTER`, `LINK_GAMBLE`, `LINK_ENDING`, `LINK_TUTORIAL`, `LINK_BY_PLACE`) — shows the exact set of ADV scene types Phase 2's scene warper needs to cover!
