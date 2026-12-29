# Graphics brief - Geometry Duel (PlayStation), GFX-13: notes on the concept art

The GM gallery's "Art" button shows 204 scanned design sheets (640 x 480) with the designers' Japanese notes. You put
those notes into English on the sheets named in your dispatch. Do it all yourself: no subagents.

## Files
- `work/genga/view/NNN.png`: the original at 2x with a ruler in sheet pixels (yellow numbers; the faint magenta grid is
  every 40 px and is not on the sheet). Read these images one at a time.
- You write ONE file, `script/gfx/genga/<first>-<last>.tsv` (name in your dispatch). Rows, tabs between columns:
  `sheet cover text size jp en`. `script/gfx/genga/pilot.tsv` is a finished example; the docstring of `tools/genga.py` explains
  the columns. Never edit the tools, the pilot, the glossary or another agent's file; no builds, no git.
- The output of commands and whole-file reads is trimmed here: read long files in parts.

## Work, a few sheets at a time
1. Read the view. List every piece of Japanese, however small or faint: headers, arrows' labels, vertical notes, sound effects,
   words the edge of the scan cuts off. Zoom when unsure: `python -X utf8 "<SKILL>/scripts/sheet.py" --help` (crop, zoom), or crop
   with a short Python command.
2. Write its rows. Latin letters, numbers, circled numbers, arrows and boxes already on the sheet stay: don't cover them,
   don't repeat them in the English. A cover that must take in part of a mixed line ("66 virus act. sky B") takes
   the whole line, and the English gives all of it.
3. `python -X utf8 tools/genga.py draw NNN ..` lists problems and writes `work/genga/out/NNN.png` (2x, no ruler). Look at every
   sheet: nothing left of the Japanese, no piece of the drawing wiped, English readable and next to what it describes.
   Fix and redraw until it is right. A message "English over the drawing" is a warning: move the text box to clean paper if there is any.
A sheet without Japanese gets one row: the number, then `-` in the five other columns. Every sheet of your range must be listed.

## Covers and text
- Covers wipe everything inside. Follow the writing closely (2-3 px of margin), one rectangle per line where the drawing is near;
  for slanted writing use several small rectangles in a staircase.
- The English may use a different box, and should where a vertical note is narrow: put it beside the arrow on clean paper. `,90` at the end of
  the box runs it downwards; use that only when there is no room for level text.
- Keep the size near the original's (usually 12 to 16). Notes at the edge keep to the sheet: x + w <= 640, y + h <= 480.

## English
- What the designer meant, short, as a working note: "Rotates in the attack motion", not a word-for-word gloss. Plain ASCII.
- Terms: ウイルス Virus, セラミック Ceramic, ドラッグ Drug, レーザー Laser (elements); 地上 Ground, 空中 Sky, 地下 Underground;
  act Active, プラント Plant, ウェポン Weapon, エンバイロメント Environment, ファイター Fighter; モーション Motion; 正面/フロント Front, 横 Side,
  後ろ/リア Rear, 上から From above, 下から From below, うら Back; 攻撃時 When attacking. Header lines: "No. 6 Attack/Defense/Repair" /
  "B, Ground, Ceramic, Active".
- A header may name the GM: use the game's own English. Find the Japanese name in `script/EXE.json` (box `card_name`) or `glossary.md`.
- Sound effects as English ones (ドカン BOOM).
- Handwriting you can't read: mark it `{?}` in `jp`, translate what is sure, and give the likely meaning. Writing cut by the edge of the scan:
  `{cut}` in `jp`; translate the part that makes sense, and list both kinds in your report. Never leave Japanese on the sheet because it is hard to read, and
  never invent a detailed sentence: "(cut off)" is a valid translation of a fragment without meaning.

## Report (your final message, short)
Sheets with notes, sheets without, readings you are unsure of (`sheet: what you read, why`), anything the tool can't do.
