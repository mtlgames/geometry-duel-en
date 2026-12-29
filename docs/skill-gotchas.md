# Skill Gotchas

- `references/emulator-qa.md`: PCSX-Redux `L.on_exec` hooks cannot redirect execution via `regs.pc = ...`; modify RAM flags or GPR arguments read by native code instead.
- `references/emulator-qa.md`: On PS1 games where all overlays load to one base address (here `0x800c6690`), every `L.on_exec` hook registered on an overlay address must guard on the current-overlay ID at entry so it never fires in another overlay.
- `references/emulator-qa.md`: PS1 `scph5500.bin` BIOS boot takes ~804 frames before `SLPS_015.75` reaches `main()`, so cold-boot warp runs need >= 1400 frames.
