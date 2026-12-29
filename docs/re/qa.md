# QA: tour, saves, playtests

## The tour (`tools/tour.py`)

- Shows every string of the build and every menu, once each, and shoots them. Three kinds of run:
  - `dpk01`..`dpk12`, `names_*`: `tools/debug/play_dpk.lua` plays all story scripts through the game's own runner. It
    rewrites each record's next-record byte, so all records of a script show in order, whatever branch they are on.
    Scripts that branch on the last duel read `+0x9E8` (-1 before any duel, which loops forever): it is pinned to 0.
  - menu runs: `warp.lua` lands on a scene and presses the keys in `RUNS`, one shot per key.
  - strings a normal visit cannot show (error messages, 30 help lines, 44 speakers): `swap.lua` puts them in the box in
    turn, at the point where the game passes the string to the renderer.
- `--jp` runs the same on the original disc into `work/qa/tour_jp`, same file names, for side-by-side review.
- Coverage: `draw.lua` logs what the renderer receives, `tour.py` maps it back to string ids (`build/strings.tsv`) and
  ends with `textcover.py`. Strings drawn as part of a longer line (W/L, "/", the save slot template) are matched by
  their bytes inside that line.
- The status panel (0x8001F550) takes a card (a0) and an ability **slot of that card** (a2), not an ability number. The
  281 ability rows are at 0x8006DFEC, 0x38 bytes each, card at +2, the rows of one card adjacent.
- Battle HP (0x800EAACC player, 0x800EAACE opponent) is read once, when the battle starts. Holding it later does nothing.
- Sheets are 2x with three frames each: beside its Japanese twin a 1x sheet came back "unreadable".

## Saves the tour needs

`work/` is not in git. Rebuild these from `work/saves/base.mcd` (a card the game wrote) with `tools/debug/save.py edit`:

```sh
E="python -X utf8 tools/debug/save.py edit"; W=ＷＷＷＷＷＷＷＷＷＷＷＷ; D=ＷＷＷＷＷＷＷＷＷＷ
$E work/saves/base.mcd work/saves/stress_long.mcd --slot 0 --hero $W --navi ＭＭＭＭＭＭＭＭＭＭＭＭ --money 999999 --hp 99 \
   --memory 50 --all-gms 99 --clear-count 9 --deck-name 0 $D --deck-name 1 $D --deck-name 2 $D --deck-name 3 $D --deck-name 4 $D
for s in 1 2; do $E work/saves/stress_long.mcd work/saves/stress_long.mcd --slot $s --copy-from 0; done
$E work/saves/base.mcd work/saves/stress_short.mcd --slot 0 --hero Ａ --navi ｉ --money 0 --hp 1 --memory 4 --clear-count 1 --deck-name 0 Ａ
$E work/saves/base.mcd work/saves/stress_mixed.mcd --slot 0 --hero Ａあ漢ｂ１ --navi ナビさん --money 1 --chapter 15 --deck-name 0 "Ａい　字Ｚ"
```

`test_ch1_rich.mcd` is described in `docs/re/marker.md`.

## Visual review

```sh
python -X utf8 tools/skill.py qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/geometry_duel_en.bin \
   --text-src "script/**" --export build/text.tsv --cover work/qa/cover --strings build/strings.tsv
python -X utf8 tools/skill.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --size 48 --out-dir work/qa/chunks
python -X utf8 tools/skill.py vqa.py codex work/qa/chunks/*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md \
   --glossary glossary.md --jp work/qa/tour_jp --jobs 6
```

About 40 minutes for all sheets; a later round only covers the sheets whose pixels changed.

## Playtests (`tools/playtest.py`)

- Writes a savestate at the start of each of the 35 chapters. `warp.lua` with `CHAPTER=N ADV_INIT=0` lets the game set up a
  new scenario, and gives the event loader (0x800CD764, a0 = chapter) another chapter on its first call.
- `tools/debug/win.lua` makes the opponent start with 0 HP, so ending the first turn wins. It patches the loaded overlay
  and needs no debugger, which `play.py` does not switch on.

## Japanese left on the disc (`tools/leftover.py`)

Every run of kana or kanji in the program and script files needs a reason: a moved string's old place, the unused card
commentaries, the keyboards' Japanese pages, the drafts after the end of the script table, or its own line in
`docs/jp_kept.tsv` (debug console messages, placeholders, code that decodes as kana).
