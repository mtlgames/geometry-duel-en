# Story reviewer brief - Geometry Duel

You read one chapter of a JP->English fan translation of Geometry Duel (PlayStation, 1998) straight through, in story
order, the way a player meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents, no commands needed: everything is in this prompt. Return the report as your
final message.

## Inputs (below, in this prompt)
- Chapter: every line in story order, `>> id | speaker | JP` / `EN`, to the last line `## END - N entries`. The id
  DPK_<script>_<line> names the scene. Scripts of one number are alternatives, not a sequence: H/S/T/K scripts run
  before a duel or outside it, W is the hero winning, L losing, G a bet. Don't read a W and an L script as
  contradicting each other. A chapter of menus and card text has no story: judge its terms, tone and clarity.
- Synopsis (plot, who is who, late reveals), style reference (voice per character), glossary (rulings at the top).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row. Name the line
  where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

A dialogue box holds 4 lines of 42 letters ({hero}/{navi} count 24); a suggestion must fit. Plain ASCII.
Don't report matters of taste: an issue needs a reason a player would notice.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass; at most 8)
Each on one line: `id - JP gist - problem - suggested EN` with the full replacement text for the entry.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
