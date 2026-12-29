# Geometry Duel - English translation patch v{VERSION}

Unofficial English fan translation of Geometry Duel (ジオメトリーデュエル) for the PlayStation, Takara, 1998, SLPS-01575.
This zip holds a patch only. You need your own dump of the Japanese disc.

## The dump you need

One track, MODE2/2352, .bin + .cue:

{BASE}

## How to apply

1. Get an xdelta patcher: xdelta3 (command line), Delta Patcher or xdelta UI.
2. Patch the .bin (not the .cue) with `Geometry_Duel_EN_v{VERSION}.xdelta`. On the command line:

   `xdelta3 -d -B 512891232 -s "Geometry Duel (Japan).bin" Geometry_Duel_EN_v{VERSION}.xdelta geometry_duel_en.bin`

3. Copy the .cue, name it `geometry_duel_en.cue` and change the file name in its first line to `geometry_duel_en.bin`.
4. Open the new .cue in your emulator.

The patched .bin should be:

{PATCHED}

If the patcher complains, your dump is a different one: compare it with the values above.

**Start the game from a cold boot.** Savestates made on the Japanese disc bring the Japanese code and graphics back.
Memory card saves from the Japanese disc work.

## What is translated

Everything: the story, mail, menus, cards and their effects, tutorials, the graphics with text, the designers' notes in
the concept-art gallery, and the credits. The tutorial movie has English subtitles and labels.

- The confirm button is circle, as on the Japanese disc.
- The name and deck keyboards open on the ABC page. The Japanese pages are still there. Names can be 12 letters long,
  deck names 10.
- Names typed on the Japanese disc stay as they were typed.

## Known issues

- A few staff names in the credits have no published English spelling and use the most common reading.
- Tested in PCSX-Redux. Not tested on a console.

Found a problem? Open an issue on the project page, https://github.com/mtlgames/geometry-duel-en, if you can with a
screenshot and your memory card file or savestate.

## Credits

The translation and tools were made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.

Geometry Duel is (c) Takara. This project is not affiliated with them. Please don't share pre-patched discs.
