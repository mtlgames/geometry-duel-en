# Translator brief - Geometry Duel (PlayStation, 1998)

You translate part of the Japanese script of Geometry Duel into English for a fan patch. It is a near-future story game
about a cocky teenage duelist who stakes holographic GMs (Geometrix) in arcade duels and gets pulled into a corporate
plot; the tone runs from slapstick to heartbreak.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - character voices and approved example pairs. Match this voice; where a line there is a
   line of your batch, use that English.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch. Also read `glossary.md` (rulings and recurring phrases).
3. `docs/synopsis.md` - plot, routes, who is who and the late reveals. Don't give a reveal away early; keep early lines
   consistent with what comes later.
4. For a small term the glossary lacks: grep `work/tmp/term_candidates.tsv` and use its English.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese` - form is dialogue | choice | event_title; `{br}` separates the lines of
one Japanese box (translate the box as one utterance; its breaks mean nothing). Lines are in script order: use the
neighbours for context. The id is DPK_<script>_<line>; W scripts are the hero winning, L losing. A line whose Japanese
occurs in several scripts appears once and is copied everywhere, so keep such stock lines free of local context.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`, `~`. No arrows, hearts or
accents. The box wraps by itself at word boundaries; write `{br}` only where a break must fall (a beat, a new sentence
that should stand alone).

## Limits
A dialogue box holds 4 lines of 42 letters; a player's name counts as 24. Aim for 130 letters or fewer. Choices: 20
letters. Event titles: 24 letters.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run one line with `python -X utf8 tools/batches.py fit --id DPK_01001H_003 "text"`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must turn into English devices, not vanish (see the
  voice table). A line any speaker could have said is a mistake.
- The speaker column shows the label on screen. {navi} is three different speakers over the story (synopsis).
- Use names and terms exactly as in the glossary. Never abbreviate to fit. If a line can't fit without losing meaning,
  keep the meaning and report it as `LONG: id`.
- Honorifics stay, hyphenated (Marie-chan); Western name order. 「」 -> "...", 『』 -> '...', ・・・/…… -> `...`, ！？ -> `!?`.
- Placeholders {hero} and {navi}: copy every one; singular-safe pronouns, no a/an right before one, no suffix glued on
  except -san.
- Parenthesised Japanese lines are the hero's thoughts: keep the parentheses.
- Natural spoken American English. "It can't be helped", "as expected of", "that person" and the like are failures.

## Consistency
Never edit `glossary.md`, `tools/` or `script/`. For a recurring name or term not in the glossary, pick a form, use it
consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
