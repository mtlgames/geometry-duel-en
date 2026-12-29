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
| D9 | 2026-12-29 | Publishing | release, stop at the zip | **Replaced by D21 for v1.0.** The run ends at a built and verified release zip. Never `gh release create`, never change the repo's visibility. |
| D10 | 2026-12-29 | The 190 card commentaries (`card_flavor`, 0x8001034C..0x800178C0) | translate, leave | Agent ruling: left untranslated. No code or data refers to their table 0x8006C004 or its renderer 0x8002585C, and they describe an older card list. Players never see them. Their ~29 KB is free space for longer English strings. |
| D11 | 2026-12-29 | Handwritten margin notes on the 204 concept-art sheets (`GALLERY/GENGA.VDF`) | redraw, keep | **Replaced by D15.** Agent default: kept Japanese, as archive artwork. A redraw would put 125 MB of original art in the patch. Listed for the owner in `docs/status.md`. |
| D12 | 2026-12-29 | GEOMETRY FIGHTER in the tutorial text | keep, Geometry Duel | Agent ruling: Geometry Duel. The tutorial kept an early working title, and two names for one game only confuse. A reviewer preferred the old title. |
| D13 | 2026-12-29 | Letters for the ability icons 攻防機機回運 | words, letters | Agent ruling: A D S S R F (Attack, Defense, Special, Repair, Fate). The battle screen of the original already uses A D S R. |
| D14 | 2026-12-29 | Staff names without a published English spelling | leave Japanese, most common reading | Agent ruling: most common reading, Western order (`script/fmv/credits.tsv`). Wrong readings are possible for a few names. |
| D15 | 2026-12-29 | The designers' notes on the 204 concept-art sheets, and the game screens filmed in the tutorial movie | keep Japanese (needs the owner's word), English | English. D5 says all graphics text and the owner agreed to no exception, so D11 fell in the phase 6 review. Notes: `script/gfx/genga/`, drawn by `tools/genga.py`. Filmed screens: `ui` rows of `script/fmv/tutorial_captions.tsv`. Only pixels under a note change, so the patch carries those, not the 125 MB. |
| D16 | 2026-12-29 | ストック in the tutorial movie and the button help | Stock, Buffer | Agent ruling: Buffer. It is the row of cards the battle screen calls Buffer, and one thing keeps one name. |
| D17 | 2026-12-29 | 付着型 and 付着エンバイロ on the concept art | attached, attaching, attachment | Agent ruling: "Attach type" and "Attach Environment", the same on every sheet. |
| D18 | 2026-12-29 | 攻撃力 and アクティブ in menus, card effects and the tutorial movie | ATT / Active, full terms | Full terms, by D4: "Attack Power" and "Active GM", also where the Japanese says アクティブ alone. "ATT" stays only where the Japanese itself writes ＡＴＴ (four card names and tutorial line TU_820_031, which explains it: the game's own status panel prints ATT). |
| D19 | 2026-12-30 | How player names show in English text | halfwidth in RAM and saves, or converted when drawn | Agent ruling: stored fullwidth as before (old saves and the save layout unchanged), drawn as ASCII in dialogue and the speaker tag. The name entry and save slots show them fullwidth. |
| D20 | 2026-12-30 | How the movies get English | re-encode, or draw at run time | Agent ruling: painted into the decoded frames at run time (`tools/movie.asm`). No video data in the patch. The TAKARA STAFF credits columns are centred rather than left-aligned, so long names don't collide. |
| D21 | 2026-12-30 | Publishing v1.0 | publish, stay at the zip | The owner asked to publish v1.0 and then clean up. Replaces D9 for this release; later releases still need the owner's word. |
