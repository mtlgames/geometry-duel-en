# Marker disc and English renderer

## Reproducing phase 5

Use the phase 2 edited card `work/saves/test_ch1_rich.mcd`.

1. `python -X utf8 tools/marker.py build` unpacks the hashed original, writes paired markers, assembles the hook and repacks `build/marker/geometry_duel_en.cue` and its BIN. The identity build stays separate.
2. `python -X utf8 tools/debug/measure.py --suite` runs ordinary boot smoke, 26 base scenes and 19 focused cases from cold boot. Interpreter screenshots and draw logs live in `work/qa/marker/`.
3. `python -X utf8 tools/marker.py check` exports `work/qa/markers.tsv`, unpacks the actual disc and checks every ID, the font, smoke evidence, player-name expansion and all 168 glyph positions against the screenshot. It runs the skill's `boxes.py` against `docs/boxes.tsv`. The first number in each note counts lines. Widths count six-pixel letters. Apply the smallest budget across layouts.

The 2026-12-29 BIN was 512,891,232 bytes, SHA-1 `c9e1a68766bca38b5978ac083c6929b43a88eec3`. The gate covers this export and these layouts. Branch coverage, final English fit, graphics and FMV checks come later.

## Verified engine

`tools/halfwidth.asm` redirects 0x8001C288 to retired debug code at 0x80021714. For lead bytes 0x20–0x7E, two 5-bit rows separated by a pixel form an 11-bit big-endian glyph. The original expander, CLUT, VRAM transfers, NUL, CRLF, Japanese text and numeric paths remain intact. No heap changes or kanji eviction. Armips runs with -erroronwarning. The build bounds the writes.

ADV 0x800CC314 counts bytes for the typewriter and advances every 42 bytes. DPK_01001S_000 fills all four rows from x34 to x285. The arrow is above the text. The pixel check covers all printable ASCII, double spaces and descenders. TU_805_000 expands both name codes to odd-length Latin names with one pad each and uses CRLF before a full line.

Pre-wrap English by words. Pad odd lines once. Full rows advance automatically. Check the 40-byte plus CRLF boundary separately since the typewriter counts CR before LF. Preserve pair alignment around {hero} and {navi}. Use sentence spaces as padding or adjust the substitution routine to avoid gaps before punctuation. Budget 24 bytes per name for old saves and at most 198 paired bytes in a 199-byte dialogue slot.

Both keyboards have fixed two-byte grids including uppercase and lowercase. Three R1 presses plus Circle entered a fullwidth zero in both editors (`latin/entry_hero`, `keyboard/memedit_rename`). Keep both cases available, fit tab headings around the cursor positions and translate the button art.

## Field findings for insertion

- MEMEDIT_800C6A0C (Back) was missed between jump tables. The live draw trace found it. A sweep of LUI plus address/load pairs found no further unaccounted Japanese UI strings. The extraction test now checks this word.
- Of 2,999 extracted rows, 45 are data. Ten more are placeholders. ADV_800C6BF4 initializes the map before the location appears. SAVELOAD, TRADE and VERSUS upload three food samples each before overwriting them with real slot data. Filter batches with `marker.group`. Look up the remaining 2,944 two-character tags in the export. Their order depends on script order.
- SAVELOAD 0x800C9510 copies 40 bytes, overlays the name from byte 0 and ten digit bytes from +28. The same layout applies in TRADE and VERSUS. Leave 26 bytes clear, a separator at +26 and the unit at +38. The edited save shows an original Japanese name and dynamic 1020. The BIOS title and save ID stay intact. Deck reset and copy overlay the first 20 bytes with the name.
- The map takes ten cells, even for long location strings. Navigator and rename prompts also exceed their uploads in Japanese. For these fields the comparison uses the drawn JP prefix. English must fit completely.
- Pack artwork covers part of the dialogue surface. The proof uses four rows of 26 letters separated by CRLF. The shop fixture seeds both upgrade quantities and clears preceding purchases. The mail fixture supplies a real 24-byte DPK header. The center fixture displays the opponent list. The battle fixture activates the effect panel.
- Pad the eight usable battle menu letters with one space at each end to clear the metal rim. The help marquee scrolls a 40-letter upload. Pause toggles sample bytes 2–7 and 10–13. Keep the separator at +8. The status count needs space for digits after 12 letters. In the gallery prompt reserve row two for choices and the cursor.
- Card effects get six rows of 20 letters. The ruler fixture repeats one line six times to test the bottom edge. The card and skill names use separate one-row textures. See `memedit_card_info/final.png` for a regular example.

## Evidence limits

Five groups have **viewer-only** proofs. The SELECT panel displays actual resident markers through the game renderer. Re-measure a live window if a caller appears.

- `work/qa/inactive.tsv` lists 206 unconfirmed entries, still marked and checked. The 189 card descriptions have a table at 0x8006C004. The 20 × 6 renderer at 0x8002585C has no direct call, jump or function pointer in the EXE or overlays. Four type labels follow the four eight-entry control pages. Thirteen inline labels have no identified upload. The preview shows a 240-byte description and a sample of each label type.
- Two selection headings and seven command labels preload through FIGHT 0x800C6F38 and 0x800C6FA8. The trace proves the transfers. The tour did not establish a separate visible sprite for these entries. The second preview shows both headings and command samples. Recheck in battle QA.

Keep these rows available for translation. The marker disc exercises in-place slots. For longer English, separate byte limits from display limits and verify any relocated C strings and fixed-size copies before relying on extra space.
