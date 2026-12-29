# Geometry Duel English translation

Unofficial English fan translation of **Geometry Duel** (ジオメトリーデュエル, PlayStation, Takara, 1998, SLPS-01575):
the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story, mail, character profiles | Translated |
| Menus, cards, card effects, shop, battle help, memory card messages | Translated |
| Graphics with text, including the designers' notes in the concept-art gallery | Translated |
| Name and deck keyboards | English letters (the ABC page opens first); the Japanese pages are kept |
| Tutorial movie and credits | English subtitles and labels, credits in English |

Known issues: a few staff names have no published English spelling and use the most common reading. If
the opponent list at Sick Boy ever shows a row with no name, don't pick it: the game crashes, and so does the Japanese
disc (seen only when jumping to a chapter with the debug tool). Tested in PCSX-Redux, not on a console. Others:
[Issues](../../issues).

The patch is for this dump (one track, MODE2/2352): 512,891,232 bytes, CRC32 `3A65D250`, MD5
`df0c96c268f51512ccda96a2fba18e0f`, SHA-1 `994dde209bc2c2d533bb768ed94dbcf858b25ae7`. Start it from a cold boot, not
from a savestate of the Japanese disc.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/geometry-duel-en
cd geometry-duel-en
# copy your dump to: rom/Geometry Duel (Japan).bin and .cue
#   (.bin: 512891232 bytes, SHA-1 994dde209bc2c2d533bb768ed94dbcf858b25ae7; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/geometry_duel_en.cue + .bin
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Takara's and is included only so
the translation can be checked against it. Geometry Duel is (c) Takara; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
