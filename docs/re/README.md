# Reverse-engineering notes

One file per subsystem. Every finding is marked with its verification state:

- **verified** — proven by disassembly, binary round-check against the unpacked disc, or emulator boot (`work/qa/boot/`).
- **guess** — inferred from structure or pattern; promote to verified before code depends on it.

All addresses are for the clean Japanese dump checked by `rom.sha1` (`SLPS-01575`, Takara, 1998-10-29).
Web searches confirmed **no prior English fan translation, patch, or community RE tool** exists for this game.

| File | Covers | State |
|---|---|---|
| [memory-map.md](memory-map.md) | Disc header, `SLPS_015.75` EXE layout, `$gp`, BSS, 10 overlays, heap init, free space | verified |
| [marker.md](marker.md) | Paired font, marker tour, measured widths, dormant tables and template constraints | verified on stress build, preview exceptions listed |
| [insertion.md](insertion.md) | How the build inserts text, names and movie English; free space left | verified in the emulator |
| [containers.md](containers.md) | Compression (none), `.VDF` archives + 3 FAT tables, `.TIM` packs, `.STR`/`.XA` media | verified |
| [font-and-rendering.md](font-and-rendering.md) | Custom 11×11 1bpp font, `0x8001c0f0` VRAM text renderer, BIOS/Psy-Q font status, VWF notes | verified |
| [text.md](text.md) | Encoding, control codes, `.DPK` format, EXE and overlay text ranges, pointer tables | verified |
| [graphics.md](graphics.md) | Full graphics-text survey (TIMs, packs, VDF textures, tutorial slides, FMVs) | verified (survey) |
| [qa.md](qa.md) | The tour, stress saves, visual review, playtest starts, leftover-Japanese scan | verified in the emulator |
| [debug-leads.md](debug-leads.md) | Overlay dispatch, global save struct, chapters/DPKs, leftover debug code for Phase 2 | verified (leads) |
