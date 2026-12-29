# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state, or `- [x] waived: <reason>` once verified against the original Japanese disc.

Clean playtest passes (0 issues): `work/play/rc_c09_15` (Chapters 9–15, 79 calls) and `work/play/rc_c23_28` (Chapters 23–28, 80 calls).

## 2026-12-30 playtest - geometry_duel_en.cue sha1 1c4a6079eca1
Evidence: `work/playtest/rc_coldboot/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0027 - text - Edit Deck -> Set Deck - Active deck name is double-drawn with a ~3 px horizontal offset when highlighted (yellow and red text overlap awkwardly, making it look garbled; renders normally with a clean 1 px shadow once the cursor moves away in step 0028) - "Deck 1" - waived: original Japanese disc behavior (`work/qa/deck_set_jp_en.png` shows the exact same yellow+red offset double-draw on `デッキ１`).

## 2026-12-30 playtest - geometry_duel_en.cue sha1 1c4a6079eca1
Evidence: `work/playtest/rc_c02_08/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0014-0015 (in `work/play/rc_c02_08_c03`) - blocker - Sick Boy Duel Floor Talk opponent list (c03/c04) - 3rd opponent row between "Stuck-Up Mei" and "Wannabe-Pro Al" renders with a blank name ("00W 00L") and selecting it with circle crashes the game with a CPU exception (`emulator paused at frame 87, pc A0010000`); rows 1, 2, and 4 render normally and row 4 ("Wannabe-Pro Al") starts a duel cleanly - "" - waived: original game / warp-state behavior, not a translation bug (RAM dump `work/qa/dbg_crash/ram_000010.bin` at `0x801ffea0` shows char ID `0x00` pointing to the original JP null entry `0x800c7814` `　`; `ADV/IFS.VDF` and opponent-slot code are untouched by the build).
- [x] step 0003 (in `work/play/rc_c02_08_c07`) - blocker - Sick Boy Duel Floor Talk opponent list (c07) - 1st opponent row above "Sexy Mika" renders with a blank name ("00W 00L") and selecting it with circle crashes the game with a CPU exception (`emulator paused at frame 3661, pc BFC00000`); row 2 ("Sexy Mika") works cleanly - "" - waived: reproduced identically on the original Japanese disc `rom/Geometry Duel (Japan).cue` (`work/qa/dbg_jp_c07_menu/sheet.png` shows the exact same blank row 1 above `セクシーなミカ`, and `work/qa/dbg_jp_c07_crash` hits the exact same CPU exception `pc BFC00000`, exit 2).

## 2026-12-30 playtest - geometry_duel_en.cue sha1 1c4a6079eca1
Evidence: `work/playtest/rc_c16_22/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0021 - text - Chapter 18 Preliminary Round 1 Navi screen (`0021.sheet1.png` f001000-f001200) - empty dialogue box with no speaker name or text (waits for circle with `<<` and `>>` arrows) right after Navi's "Hiii, Master! Long. Time. No..." and before Ride's "Hey, what's wrong?" (compare with step 0068 where Navi's silent pause explicitly displays `Navi` + `......`; check against JP `18014H` whether a silent `......` or pause belongs here) - "" - waived: original Japanese disc behavior (`work/disc/tree/ADV/DPK.VDF` offset `449494`, `18014H` record 3 has all-zero speaker and text bytes in the original JP disc).
- [x] step 0060 - wording - Chapter 22 The Slums (`0060.sheet1.png` f000100-f000300) - title inconsistency for Misaki across back-to-back scenes: YOYO's mail at step 0055-0057 calls him "Dr. Misaki" three times ("About Dr. Misaki", "Dr. Misaki... Currently missing.", "a photo of Dr. Misaki"), while Ride immediately calls him "Professor Misaki" upon arriving in The Slums - "Oh, man. How am I supposed to find Professor Misaki in a place like this?" - waived: matches the Japanese original (YOYO consistently uses `ドクター・ミサキ` in `21001H`/`27114K`/`29007T`; Ride, Izuru, and map labels use `ミサキ教授` in `22008H`/`27114K_033`/`29001T`/`29008T`/`29009H`/`35010S`/`ADV_800C7504`).

## 2026-12-30 playtest - geometry_duel_en.cue sha1 1c4a6079eca1
Evidence: `work/playtest/rc_c29_34b/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0049 - wording - Ending narration (`0049.sheet1.png` R4C1–R4C2, `DPK_36109W_046..047`) - Ride's sentence breaks across two pages after "their secret ledgers..." and resumes with "...Dornan of the Net Police" - "(Everything I got by hacking Ting Ting with the 'Spirit Kings'... Proof of their illegal experiments, their secret ledgers..." / "...Dornan of the Net Police took it all as if he'd been waiting for it.)" - waived: matches the Japanese original (`DPK_36109W_046` ends `裏帳簿のデータを……` and `DPK_36109W_047` resumes `……ネット警察のドーナンは……`).
