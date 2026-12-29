# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers, given with the one-shot run's prompt on 2026-12-29.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-29 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-29 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-29 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-29 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work first. The owner gave no separate answer. |
| D5 | 2026-12-29 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards). The original Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-29 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking. |
| D7 | 2026-12-29 | Review agent | claude, codex, opencode, antigravity | codex, through the skill's `review_agent.py`. |
| D8 | 2026-12-29 | Existing saves or savestates | provide, none | None: build the debug tool as usual. |
| D9 | 2026-12-29 | Publishing | release, stop at the zip | The run ends at a built and verified release zip. Never `gh release create`, never change the repo's visibility. |
