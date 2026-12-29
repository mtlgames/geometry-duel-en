# Translation reviewer brief - Geometry Duel

You review one batch of a JP->English fan translation of Geometry Duel (PlayStation, 1998): a near-future story game
about teenage duelists who stake holographic GMs (Geometrix) in arcade duels. Read-only: no edits, no git, no subagents,
no commands needed: everything is in this prompt.
The check tool already enforced ids, placeholders, encoding, box width and glossary spellings: judge translation
quality. Return the report as your final message; the controller saves it.

## Inputs (below, in this prompt)
- Pairs: every translated entry as `>> id | JP` / `EN` with +-2 context lines, to the last line `## END - N entries`;
  state N in your report.
- The glossary (rulings at the top, binding), the style reference (voices), the synopsis (plot, reveals).

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency: glossary names and terms; how characters address each other, stable within a scene.
- Jokes and wordplay that lost their punch; abbreviated names or terms; stock phrases that read awkwardly.
- Voice, against each speaker's style-reference row: quirks, register and emotional intensity must come through, not be
  normalised into neutral prose. Rough ぜ/ねぇ, feminine かしら/わよ/のね and old-man じゃ/のう flatten most often.
- Naturalness: spoken American English; no translationese.
- Rules text (tutorial, card effects): the rule must be exactly right.

A dialogue box holds 4 lines of 42 letters ({hero}/{navi} count 24); a suggestion must fit. Plain ASCII, `...`, `--`.
Don't report matters of taste: an issue needs a reason a player would notice.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a character's voice flattened, joke dead)
#### Minor (style - these are deferred to one polish pass; at most 10)
Each on one line: `id - JP gist - problem - suggested EN` with the full replacement text for the entry.
### Assessment
Approved | Needs fixes - one sentence why.
