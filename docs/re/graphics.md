# Graphics-Text & FMV Survey (Phase 1)

Surveyed every standalone `.TIM`, every `CHIM/*.DAT` TIM pack, every `ADV/STIM.VDF` / `ADV/BACK2.VDF` / `ADV/PERSON.VDF` / `ADV/GALLERY.VDF` texture, sample `GALLERY/GENGA.VDF` frames, and all 4 `CHIM/*.STR` FMVs via **both 1:1 visual contact-sheet inspection and `ocr_jp.py`**.

Standing owner rulings (`docs/decisions.md`):
- **D3:** Credits → **English**.
- **D5:** Translate **all** graphics text (titles, menus, banners, cards). Original Japanese logo stays only if it has no official English version (here `GEOMETRY DUEL` is already English).
- **Skill default:** Voiced FMVs get English subtitles.

## 1. Graphics-Text Redraw Table (In Scope)

| ID | File (and Duplicate Copies) | Sub-index / Size / BPP / VRAM | Japanese Content | Screen / Usage | Redraw Plan |
|---|---|---|---|---|---|
| `GFX-01` | `CHIM/TITLE.DAT` | TIM[4] (256×240, 8bpp, `704,0`) + TIM[5] (64×240, 8bpp, `832,0`) | Red katakana subtitle `ジオメトリーデュエル` below English `GEOMETRY DUEL` logo | Title screen (`TITLE.BIN`) | Cleanly remove katakana subtitle (restore metallic badge/grid behind it), keeping English `GEOMETRY DUEL` logo |
| `GFX-02` | `ADV/BGMAIN.TIM` + **duplicate** `ADV/STIM.VDF:BGMAIN.TIM` | 320×240, 8bpp, `320,0` | Right-side button legend: `○ 入力`, `× 取消`, `▶ 終了` | Name entry (`ENTRY.BIN`, `ADV.BIN`) | Redraw legend: `○ Enter`, `× Delete` (or `Cancel`), `▶ Done` |
| `GFX-03` | `ADV/BGMAIN2.TIM` | 320×240, 8bpp, `832,0` | Same button legend (`○ 入力`, `× 取消`, `▶ 終了`) over Navi portrait background | Navigator name entry (`ENTRY.BIN`) | Same English legend as `GFX-02` |
| `GFX-04` | `CHIM/MNAME.TIM` | 320×240, 8bpp, `320,0` | Same button legend (`○ 入力`, `× 取消`, `▶ 終了`) on transparent BG | Deck rename screen (`MEMEDIT.BIN`) | Same English legend as `GFX-02` |
| `GFX-05` | `CHIM/KIOKU.DAT` | TIM[16] (256×72, 8bpp, `512,58`) | 6 kanji spec/action icons (2 rows: blue & red): `攻 防 機 機 回 運` | Deck editor (`MEMEDIT.BIN`) | Redraw as crisp English single-letter icons matching battle `A D S R F` style (e.g. `A D S E R L` or consistent glossary initials) |
| `GFX-06` | `CHIM/TRADE.DAT` | TIM[16] (256×72, 8bpp, `512,58`) | Same 6 kanji spec/action icons (`攻 防 機 機 回 運`, blue & red) | Trade screen (`TRADE.BIN`) | Same English icons as `GFX-05` |
| `GFX-07` | `DATA/TIMA/F_TIMAL3.TIM` TIM[0] + **duplicate** `DATA/TIMA/ICON.TIM` | 256×72, 8bpp, `512,0` | `A D S R F 運` (5 English letters + 1 kanji `運` in both blue & red rows!) | Battle HUD (`SLPS_015.75` / `FIGHT.BIN`) & Gallery (`GALLERY.BIN`) | Redraw kanji `運` to matching English letter (e.g. `L` for Luck/Transport — confirm meaning from script in Phase 4/6!) in **both** `F_TIMAL3.TIM[0]` and `ICON.TIM` |
| `GFX-08` | `DATA/TIMA/F_TIMAL1.TIM` | TIM[3] (252×255, 4bpp, `768,0`; note `plen` quirk in `containers.md`) | 6 battle phase banners: `実行フェイズ_`, `攻撃指定フェイズ_`, `防御指定フェイズ_` (×2 sets) | Battle phase transitions (`SLPS_015.75` / `FIGHT.BIN`) | Redraw all 6 banners in matching pixel style (`MOTION PHASE`, `ATTACK PHASE`, `DEFENSE PHASE` — match glossary!) |
| `GFX-09` | `GALLERY/GLYBG.TIM` | 320×240, 8bpp, `0,0` | Bottom-right button legend: `△ ステータス`, `原画 □`, `○ 3D`, `× ギャラリー終了` | GM Gallery (`GALLERY.BIN`) | Redraw legend: `△ Status`, `Art □`, `○ 3D`, `× Exit` |
| `GFX-10` | `ADV/BACK2.VDF:B_54.TIM` | 320×240, 16bpp | Tutorial slide: blue box `記憶` ("Memory") | In-game tutorial (`ADV.BIN`) | Redraw `記憶` → `MEMORY` (or `DECK`, per glossary) |
| `GFX-11` | `ADV/BACK2.VDF:B_55.TIM` | 320×240, 16bpp | Tutorial phase flowchart: `メイン・フェイズ`, `インターセプト・フェイズ`, `モーション・フェイズ`, `攻守交代` | In-game tutorial (`ADV.BIN`) | Redraw all 4 flowchart labels in English |
| `GFX-12` | `ADV/BACK2.VDF:B_72.TIM` | 320×240, 16bpp | Tutorial status-window mockup (`突撃艇`, `使用可`, `攻撃`, `敵１体を攻撃して１ダメージ`, `SPEC ICONS: 攻防機機運回復`) | In-game tutorial (`ADV.BIN`) | Redraw mockup text & spec icons in English (plus optionally fix `"CURTRIDGE"` typo) |

### Checked & Clean (No Japanese Graphics Text)
- `CHIM/CARD.DAT` (4 TIMs: GOS tiled BG, memory card icon, avatar), `CHIM/VERSUS.DAT` (3 TIMs: GOS BG, memory card), `CHIM/TITLE.DAT` TIM[0..3,6] (TAKARA, DIGITAL TRADING, `PRESS START BUTTON`), `CHIM/KIOKU.DAT` & `TRADE.DAT` TIM[0..15,17] (BG, GM thumbnails, `0123456789- CARTRIDGE`, `A E I S` attribute badges, boxes/cursors).
- `DATA/TIMA/BK3D0001..0004.TIM` (battle arena BGs), `BUFALL.TIM`, `GF0001.TIM`, `ICON_DA.TIM`, `ICON_DA1.TIM`, `LIFE.TIM` (English `A-Z`, `PLAYER1/2`), `MENUWAKU.TIM` & `F_TIMAL2.TIM`, `P_ALL.TIM`, `ST_WAKU.TIM` (English `NAME/HEIGHT/VIEW/TYPE/ELEMENT/ATT/HP/STATUS/SPEC`), `STATUS3.TIM` (English `BUFFER/FIELD/CARTRIDGE`; note `F_TIMAL1.TIM[1]` has typo `CURTRIDGE`), `Z_ALL.TIM`.
- `ADV/STIM.VDF` (`C_01..C_16.TIM` event CG thumbnails, `MAP.TIM`, `MAPCUR.TIM`, `MAPPRE8.TIM`, `SHOPGODS.TIM` — all English labels `MEMORY +1`, `HP +10`, `GMD`, `Fantasm`, `Geometrix`, `the Third`, `speziell`).
- `ADV/BACK2.VDF`: `B_01..B_34` (story locations — English signs like `CONNECT`, `G.M.B`), `B_50..B_53`, `B_56..B_71` (English tutorial slides; note minor original typos `"Wepon"`, `"destory"`).
- `ADV/PERSON.VDF`: `P_01..P_65` character portraits — all clean except `P_33.TIM` (unused pink-rectangle dev placeholder).
- `GALLERY/GMNUMBER.TIM`: numeric grid `001..204` only.
- `DATA/TMS.VDF`: 257 3D GM/stage textures (`GM000..GM400`, `GRID01..19`, `WALL00..19`) — 3D model textures only (**verify during Phase 8 tour**).

### Special Case: `GALLERY/GENGA.VDF` (204 Concept Art Sheets, 125 MB) & `GALLERY/001.TIM`
- High-res `640×480` 16bpp scanned designer concept sketches ("原画" / Genga) with tiny handwritten Japanese production notes in the margins.
- **Note for Phase 6 / Owner Waiver Check:** Translating/erasing 204 scanned hand-drawn concept-art margin scribbles (125 MB raw) is normally kept as original Japanese archival artwork (would also explode xdelta size past `patchaudit.py`'s 16 MB carry limit). Flag explicitly in the Phase 9 waiver review if not translated.

## 2. FMV Survey (`CHIM/*.STR`) (**verified** via `str2352.py` + `ffmpeg` frame sheets)

| File | Duration / Size | Japanese Content | Translation Strategy (Phase 5/6) |
|---|---|---|---|
| `CHIM/LOGO.STR` | 1.7 MB | Alias of LBAs 0–843 (see `containers.md`) | Preserve the directory entry. There is no separate movie to redraw. |
| `CHIM/OP.STR` | 60.3 s / 21.1 MB | Anime opening movie (`320×240` + XA music); no burned-in JP credits | Verify audio track in Phase 6 (music only vs spoken narration; subtitle at runtime only if spoken) |
| `CHIM/STAFF.STR` | 129.1 s / 45.2 MB | **Full scrolling credits** (white text on pure black background, JP/EN staff & voice cast) + XA music | **In scope (D3: English credits).** Because video is white text on pure black, either render freshly encoded English credits video frames (preserving original XA audio sectors so xdelta carries 0 original video) OR render live English credits in `STFROL.BIN` over the XA audio! |
| `CHIM/TUTO.STR` | 235.2 s / 82.4 MB | **Voiced gameplay tutorial** (`320×240` + XA voice) with burned-in Japanese callout text (`２・エネルギープラントを出す`, `攻撃指定フェイズ`, `方向キー`, `△ボタン`, `５・デュエルの流れ`, `デッキ編集画面`, etc.) | **In scope (voiced FMV subtitles).** Do **not** re-encode 82 MB of video (would trip `patchaudit.py`'s 16 MB `MAX_CARRY_MB` gate). Instead, hook **`BIN/STFROL.BIN`** (488 KB, dedicated FMV player for `TUTO.STR` & `STAFF.STR`) to draw timed **runtime English subtitles** (plus translated section/callout captions) via GPU `SPRT` synced to the STR frame counter! Zero video re-encoding, crisp native-res subtitles, tiny patch. |
