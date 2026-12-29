# Visual-QA reviewer brief - Geometry Duel (PS1)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- The original disc's sheets (`work/qa/tour_jp/`, same ids, same tile order) and `glossary.md`.

## Judge
Sheets are contact sheets: several screenshots of one run in reading order. An `issue` is any of:
- Japanese still visible on the English side, except a player's own name (see below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its box, a label, a button;
- a box, bar or highlight that is too small for its text or cuts it;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a one-word last line, a line that ends mid-sentence at the page's end;
- an empty box where text belongs (the original has text there);
- a cursor or icon covering a letter; two choices under one cursor; text left over from the previous entry or screen;
  Japanese pixels left beside English;
- a name or term that differs from `glossary.md`.

A defect that repeats across tiles or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`.

Give the tile (row and column), the text and what is wrong. Report only what you can see: for a letter you cannot
read, say so.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink, a banner being revealed;
- a black or half-loaded screen where the original has one too;
- anything the same in the original's sheet, and a frame that differs only by timing or by the computer player's moves;
- names typed fullwidth (wide letters) in name entry, save slots and deck names; dialogue shows them in normal letters;
- runs named `long_*` and `names_long` use 12 letters W and M as names, `mixed_*`, `names_mixed` and `names_jp` use
  Japanese names on purpose (Ａあ漢ｂ１, ナビさん, ライド, ナビ): the names must be whole and inside their box, not English;
  the saves in `save`, `load`, `trade*`, `versus*`, `save_messages` belong to a player called テスト;
- runs named `*_messages`, `shop_lines`, `map`, `labels`, `center_names`, `pre_duel_menu`, `fight_controls`,
  `fight_help` put strings in a box in arbitrary order to check their size: two lines that make no sense together, a
  shop line over the pack picture, or a label in a card's name field are fine; judge fit, letters and Japanese only;
  in `*_messages` a line may also stop at 28 or 30 letters: the picture keeps the size of the message it replaces;
  a second line of one word ("failed.") is a line of its own that several messages share;
  in `labels`, "#" for the original's "■" is a leftover the game never shows;
- `fight_help` shows a scrolling line in a small window: only part of it is visible at a time;
- the keyboards' Hiragana, Katakana and Kanji pages: kept on purpose beside ABC, only their tabs and buttons are English;
- in movies, a red circle or arrow the original draws over a menu to point at it;
- a one-word last line in the designers' handwritten notes (`gallery_art_*`): they are fitted around the drawings;
- a label up to half a letter (3 px) left of centre: letters are drawn in pairs, so odd lengths end in a blank;
- Japanese deck and player names in the `mixed_*` and `trade_*` sheets: they come from a Japanese save;
- "GM" after the count on a save slot: the field holds two letters;
- in movies, labels that appear or go a few frames before or after the picture they belong to, during a fade;
- menu bars narrower or wider than the original's: the game sizes them to their longest text;
- the red page arrows drawn over a tutorial slide's own text: the original does the same;
- wording that differs from a glossary phrase in a line whose Japanese differs too ("You know about the 'Spirit King'?"
  is 知ってるか, not the glossary's 知らないか), and 'Spirit Kings' in the plural: there are four;
- the letters A D S R F in ability icons; the English the original already has (TURN, DECK, BUFFER, CONNECT, V-TALK);
- the logo GEOMETRY DUEL and shop or poster art in story backgrounds;
- `gallery_art`: scanned concept sheets, designers' notes redrawn in small type; a few signatures stay as drawn;
- movies: subtitles sit at the bottom, captions replace the Japanese ones at the same place. The tutorial movie says
  Attack/Defense/Motion Phase like the battle banners; only the written tutorial says Main/Intercept Phase;
- letters blurred or dimmed by the original's own fade, or a background menu dimmed behind an open box: judge its text
  in the tile where it is lit.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
