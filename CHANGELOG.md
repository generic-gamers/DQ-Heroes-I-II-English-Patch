# Changelog

## Documentation (2026-12-29)
README.md, NOTICE.md, docs/TECHNICAL.md and the READMEs under tools/ brought up to date for v1.26 and v2.00: download links and file names, test status, name length, Healie / Healix, version counts. Older statements are marked with the version they belong to. The patch itself is unchanged; the two v2.00 zips still hold the documents of the release day.

## v2.00 (2026-12-29)
Undub and Dub, for the unmodified Japanese game. The patched game is the same as v1.26, byte for byte (checked: the installer output equals the v1.26 output for Undub and Dub, emulator and Atmosphère layouts).
- **The release download contains no game data.** It has the installer, the program patch (build 44, sha256 69dd502c…) and the English text tables `translation/text_tables_<edition>.json`: for each of the 61 changed text entries, the English strings of each changed table cell (30,772 strings), the new subtitle display times and the layout of the entry. `textlib.py` applies them to the user's own Japanese entry; the result is checked against the SHA-256 of the v1.26 entry.
- **Graphics, font, English voices, the three English-picture movies and the Dub movie audio** (391 files, 1.79 GB, shared by both editions) are in the public repository generic-gamers/dq-heroes-i-ii-english-patch-assets, branch v2.00 (the installer downloads from its fixed commit 1c87ac9c2ce30ecd3ec1a3ccdaeccc8bf48390bb), as `objects/<2>/<sha256>.NNN` parts of at most 25 MB. The installer downloads them into `downloads/`, checks every part and every file against its SHA-256, retries 5 times and keeps finished parts.
- New options: `--download-only`, `--assets FOLDER` (local copy of the assets repository), `--assets-url URL` (mirror). `--exclude` also takes `voice`.
- Build tool: `tools/v2/make_v2.py` makes the release folders and the asset store from the v1.26 release data.


## v1.26 (2026-12-29)
Full patch, Undub and Dub, for the unmodified Japanese game. Content = v1.25 with program build 44 at 80% lettering (tools/dqh2_ps4text/internal_44f80.ips, sha256 69dd502c06bf07c117786c5d51acee305fdbb3a33dad1084293b5a378d2226db). Text, graphics, voices and movies are the same as in v1.25. Tested in Eden with the v1.25 Undub data. The finished v1.26 files were checked with the installer (Undub, Dub), not in a running game.
- **DQH2 manual crash fixed:** "Returning Characters", "Actions and Controls", "Preparing to Venture Forth", "Shops and Facilities" and "Setting Out on an Adventure" stopped the game. The list window has room for 16 heading letters and took the length of the heading without a limit. It now uses at most 16 slots and the storage for extra letters draws the rest. The same limit is set in the DQH1 list window. Test: tools/dqh2_ps4text/t_listhead.py.
- **DQH2 manual lists at the PS4 width** (500 px rows, was 432): "Getting Fired Up/Evading Attacks" and "The Armourer and the Orb Seller" stood out of the box.

## v1.25 (2026-12-29)
Full patch, Undub and Dub, for the unmodified Japanese game. Content = v1.24 plus everything in the "Unreleased" section below (program build 42 at 80% lettering, sha256 105fc042814d727be235a3050276e8a4358b95969e40546294fb1f9d6bb22b03). Built with tools/gfx_update.py and tools/assemble_from_release.py from the v1.24 data and checked with tools/verify_release125.py: every changed archive entry equals the new text, font or picture build, every other entry equals v1.24; voices, movie audio and opening movies are the v1.24 files, byte for byte. The points marked "100% letters only" are not in this version. The finished files have not been started in a game yet. (Later on 29 Dec 2026 they were run in Eden, Undub: most points pass; the DQH2 manual crash was found and is fixed in v1.26.)

## Unreleased (source only, internal program build 42; no patch version built)
Changes after v1.24, tested in Eden as test_29a (letters at 100%); the 80% program assembles and passes the emulated tests.
- DQH1: the hero select descriptions wrap (in v1.24 they ran off the screen on one line). DQH2 window 0x8f2ec0 takes up to 3 lines, as on the PS4.
- 33 text rows in all name Switch services and features; the multiplayer agreement screen reads as full sentences again.
- DQH1: Hero / Friend plates of the confirm page and the camera / settings help box have the PS4 size; long names are squeezed to 160 px on dialogue plates; save list columns 60 px further right; spaces count with their full width at line breaks.
- DQH1 at 100% letters only: item, recipe, ability and trophy descriptions use 28 px letters, with the ruled lines at the PS4 distances.
- DQH2: Hero / Cousin label 30 px further left. Both games: long dash and pause marks have the PS4 length.
- **Manual and action pages with Switch buttons and wording (29 Dec 2026):** 87 pages and 2 DQH2 tutorial pictures redrawn (tools/manual_switch), including the prompts inside their screenshots. "Use" prompts are A, as on the Japanese pages. PlayStation Plus / Store / Network notes now name the Nintendo Account and Nintendo Switch Online. DQH1's last page is the Square Enix support page that the Switch has there. Ragnar's "Sword Slam" is "Throwdown".
- 20 left-over text rows: online ID -> nickname, PlayStation Network -> Nintendo Switch Online, L2 / R1 / R2 -> ZL / R / ZR.
- New step tools/gfx_update.py: assemble_from_release.py took all graphics from the previous release, so pictures changed in between were lost (this is why "Throwdown" was missing in v1.23 and v1.24).
- **Interface graphics (29 Dec 2026):** labels that the PS4 English release also left in Japanese are translated (Healstones, Random, tutorial template; the counting mark is removed); Attack 4 redrawn in the style of its neighbours. Official PS4 art now complete: DQH1 "Level Up!" (was cut off) and "Paused" (glow), DQH2 "Spells and Abilities" (was our own "Weapon Skills").
- Corrected graphics errors of v1.24: ten missing and three exchanged icons on DQH1 sheet 5554; red and blue exchanged in the KOEI TECMO logo (launcher, DQH1, DQH2), in the DQH2 online sheets 8765 (which also had PlayStation buttons) and in DQH2 Loading / Connecting / Saving.
- Better texture compression (tools/bcbest.py): unchanged parts of the interface sheets keep the data of the game.
- Manual pages DQH2 8890 and 8904: the sentence about a Nintendo Switch Online membership is removed; the notes say only what the Japanese pages say.
- Text: TT-21803 had the message of TT-21787, which now has its PS4 name forms; TT-17180 / 17182 "would-be weapon of worth / wonder"; TT-17190 / 17192 "blade essence" / "blade shards".
- (solved by the points above) Known: 110 manual and action pages (DQH1 entries 5621-5663, DQH2 8838-8907) are PS4 pictures and still show PlayStation buttons and, on some pages, PlayStation services.

## v1.24 (2026-12-28)
Full patch, Undub and Dub, for the unmodified Japanese game. Content = v1.23 plus everything in the two "Unreleased" sections below (program build 37, sha256 6e7d60169d9d6921c1205bfc048f26a08efdc6d23d9dfca17143d6bb9dc0f147; text and font entries of the same build). Built with tools/assemble_from_release.py from the v1.23 data and checked with tools/verify_release124.py: every changed archive entry equals the new text or font build, every other entry equals v1.23; graphics, voices, movie audio and opening movies are the v1.23 files, byte for byte.

## Unreleased (source only, internal program build 36; no patch built, not seen in game)
- **Error in v1.23 and test_27a (program builds 34 and 35), corrected here:** the list of PS4 width limits (build17.py section 25) had been placed at 0x462764, which was taken for an unused function. It is the second half of the small DQH1 function 0x46274c. DQH1 calls that function in its battle code (0x45fe7c); it copies party, gold and item data and runs once per battle object. With these two versions the routine does not run, and other code is entered in its place. Effect in the game not known (no DQH1 battle was played with them): lost battle data or a crash is possible. DQH2, test_26a and older versions are not affected. The list is now in the old body of DQH1's print function, which nothing reaches. New check for all space the patch uses for its own code: `tools/dqh2_ps4text/codecheck.py`.
"Change everything possible to the PS4 operations." All points of the review of 28 Dec 2026:
- **PS4 keyboard for name entry in both games** (`tools/ps4kb`, build17.py sections 30 and 31): four blocks (capitals, accented capitals, small letters, accented small letters with quotes, heart and note) and back / OK, with the PS4 key places, window sizes and cursor movement. Digits and the symbols `, & : ( ) / ; + * # < > [` are gone, as on the PS4.
- **Names of ten letters** (were seven). DQH2: at most 18 bytes, an accented letter needs two, so a name made only of accented letters holds nine.
- **Accented letters and curly quotes have their own letter codes and font cells** (fontpatch.py, sections 28 and 29). They no longer take the places of ` ^ { | } ~ @ $ = _ \\, which show their real symbols again. DQH1: Alcobaça, Groß, Rá and naïve are written with all their letters (they were simplified).
- **DQH1 text without hand-made line breaks** (7,194 text rows): only the breaks of the PS4 text; the program breaks at the PS4 widths. New in the width table: battle cries, subtitles, the help bar and one more window. The complete two-line letter sign-offs of the PS4 text are in the table again (no code of the Switch program reads that column).
- **PS4 width limits for 66 one-line labels in DQH1** (`tools/namefmt/wrap1.c`): longer text is squeezed to the PS4 width instead of running on.
- **DQH1 title menu window at the PS4 size** (448x178, rows 432 wide).
- **DQH2: the step that undid "hand-made" breaks by a guess is gone**; every break in the text is kept, as on the PS4.
- Fixed on the way: typed names inside DQH1 sentences were drawn at half letter width; the memory workaround for the online name window (test_27a) is no longer needed.
- Not solved: seven DQH1 labels whose PS4 limit depends on a value not found on the Switch (0x1803ec, 0x1b21e4, 0x1dd958, 0x1eb7ac, 0x1eeaf8, 0x1f21a4, 0x1fb85c). (solved, see the next point)
- **The seven DQH1 labels solved (28 Dec 2026):** the PS4 box sizes come from the window constructors as fixed numbers, and the Switch windows have the same positions and sizes (checked in both programs). Labels: sort and button prompts of shops, item bags and the mailbox ("By Name", "By Price (Low>High)", "Remove", "Switch", "By Contents" ...). New limits in `tools/namefmt/wrap1.c`: 0x1b21e4 812, 0x1eb7ac 248, 0x1f21a4 668 (same text offset as the PS4, so the PS4 numbers); 0x1eeaf8 358, 0x1dd958 window right edge - 192, 0x1fb85c 128 or 190 by screen mode (the Switch places these texts at another offset, so the limit keeps the PS4 right edge). 0x1803ec needs nothing: the PS4 passes the measured width of the same text, which never squeezes it. Of all these texts only "By Price (Low>High)" / "(High>Low)" is longer than its limit (257 px, limit 128 or 190) and is now narrowed to stay inside the box, as on the PS4. Also corrected by the same check: 0x1daf4c (from the five window-based limits) used the PS4 offset 248 instead of the Switch offset 192. Test: tools/ps4cmp/d1lim7.py, 0 wrong.
- **Letter widths as on the PS4 (28 Dec 2026, program build 37):** every letter now advances by the PS4 width. Source: the PS4 DQH1 program's own table of 336 letters (UTF-8 code and width, file offset 0x949f20, read by its text code at 0x5963b0); its ASCII part is the same as the 96-entry table in the PS4 DQH2 program (file offset 0xc80320). Copied into `tools/ps4_letter_widths.json`; `tools/fontpatch.py` and `tools/ps4kb/gen_ext.py` use it. Before, the widths were measured from the letter pictures (ink + 2 px, space 8): 33 of the 95 ASCII characters and 18 of the 60 extra letters (accents, quotes, note, heart) differed by 1 to 4 px (space 12 on the PS4, 8 before). Æ / æ (DQH2 only) are not in the PS4 table and keep their measured width. DQH2: the PS4 table of its accented letters was not found; the DQH1 values are used (same letter pictures; ASCII, Cyrillic and symbol widths are identical in both PS4 programs). The launcher (Switch only) is unchanged. No text row changed; the game breaks the lines.
- **DQH2 hero select descriptions as on the PS4 (28 Dec 2026):** Lazarel's and Teresa's descriptions (entry 36, rows 1028, 1029) are the unbroken PS4 text again; the game wraps them as PS4 0xb3a150 does: width (756 - 288) x the screen's scale (1 or 0.85), at most 3 lines (`tools/dqh2_ps4text/tab.c` 0xad6884, `port.c`, `port.S`: the caller's scale register d9 is passed to the builder). Test: `tools/ps4cmp/d2hero.py`.
- To know: a name typed with an older patch version that contains an accented letter or a curly quote shows another symbol after the update.
- Tests (CPU emulator): see tools/ps4cmp/README.md.

## Unreleased, earlier state (source only, internal program build 35; no patch built, not seen in game)
- **Name entry box of DQH1 and DQH2 as on the PS4** (`tools/dqh2_ps4text/build17.py` section 26; PS4 DQH1 0x2a4150, DQH2 0xaf7e00). Used for the hero, cousin and friend names, and in DQH2 also for the online name.
  - Box: DQH1 384x80 at 766,552; DQH2 352x80 at 782,552 (both were 256x80 at 830,552). Text starts at 800 (DQH1) and 816 (DQH2) instead of 864.
  - No star placeholders. The name is drawn as one string at its natural letter widths (DQH1 had one letter every 32 px).
  - Cursor line right behind the last letter, 20 px (DQH1) or 30 px (DQH2) wide. DQH2 with a full name: under the last letter, as on the PS4.
  - Unchanged: seven letters (the PS4 releases take ten), keyboard, heading, letter size.
  - Test: tools/ps4cmp/name_box.py (real window routines of both games, 36 names, 0 wrong). Regression tests d2online, d2same, d2fit, d2five, d2plate, d2todo, d2nobreak, d1win and chkreloc: no new findings.

## v1.23 (2026-12-27)
Full patch, Undub and Dub, for the unmodified Japanese game. Content = v1.22 plus test patch test_27a: compared entry by entry (214 changed archive entries in Undub, 379 in Dub, launcher unchanged, all equal), same program file (internal build 34). Fonts, textures, voices and movies are the v1.22 files.
- DQH1 and DQH2: official PS4 English text for every line that has it; PS4 forms for names, articles and plurals; no text cut by a letter count; PS4 text wrapping and window sizes.
- Fixed: online name entry crash (DQH2), Ryujinx crash before the DQH2 title, freeze when a cutscene is skipped, misplaced labels (DQH1 world map, DQH2 battle display), stray unit letters.
- Added: 29 PS4 subtitle lines; Dub subtitles with the PS4 English text and times.
- Not fixed: random graphics crash (Vulkan device loss) in emulators. Not seen in game: most shops, DQH1 world map, online play, the 498 Switch-only lines without hand-made breaks, later Dub movies, real Switch.
- Build: tools/assemble_from_release.py (data from the previous release plus new text), tools/verify_release.py (comparison with a test patch). DQH_PS4BREAKS and DQH_S10 are on by default in assemble_text.py.

### Development notes for v1.23 (newest first; "not built" and "not seen" describe the state when each note was written)
- **test_27a (28 Dec 2026):** test patch with build 33 (next point), build 34 and changed DQH2 text files, for Undub and Dub. Its installer replaces test_26a, test_25a, test_24a and test_23a. The dqh2 index file is identical to the one of test_26a (a line break and a space are equally long), so the installer compares the text itself.
  - Seen in Eden (program only, with the text of test_25a, about 8 minutes, no crash): the online name entry opens, takes seven letters and is accepted; To Do line inside the page; Equipment, Attributes, Battle Records and Set Phrases complete. The online name box was made for six letters: the seventh placeholder star touches its edge. Not seen: the 498 changed lines, shops, vocations, skills, party, battle results.
  - **PS4 width limits in 42 more DQH2 text calls** (`tools/dqh2_ps4text/build17.py` section 25): 35 calls passed width 0 (no limit), 7 another limit than the PS4 (180 instead of 310 three times, 456 instead of 400, 375 instead of 300 twice, 192 instead of practically none). The instruction that sets s0 loads -k, and a short list at the entry of the text builder turns it into the PS4 width; the code is in 0x462764, a function nothing refers to. Paired by letter capacity, font size, alignment and order, positions compared where the width changed.
  - Not paired, left as they are: PS4 0x8c15ad, 0x8e5910, 0x904d69, 0x9056ad, 0x94c7fd, 0x990c95, 0x9d6b3e, 0x9fd234, 0xae3423 (no Switch text call found). 0xb3ee93 has another layout; its text "Completed" fits.
  - **498 DQH2 lines without PS4 text lose their hand-made line breaks** (assemble_text.py, kind "nobreak"); no word changed. 6 rows of entry 36 keep theirs (KEEP_HAND), because their window is not known to wrap.
  - Checked in the CPU emulator: d2fit.py (41 instructions, 0 wrong; fitting text unchanged), d2nobreak.py (498 texts, 0 need more lines), d2same.py (2,340 cases, 0 different), d2online.py (0 bad writes), test_inst27.py (installer, 24 starting situations).
- **After test_26a (source only, internal program build 33, no test patch built, not seen in game):**
  - **Crash fixed: online name entry of DQH2** (inn "Quester's Rest" in Accordia, first talk at the counter). The name entry window exists twice: in the hero screen and, for the online name, in the town screen object. Since the hero screen was extended (tools/dqh2_slots.py, stage 2) the patch put the letters of both windows into memory at the end of the hero screen object. For the online name that is foreign memory about 340 KB behind the window: 1,081 wrong writes per drawn frame, then a jump to address 0. **Released v1.22 contains the same code.** The unmodified game opens the window. The window now checks whether it is in the hero screen; if not, it uses its own memory (name 7 letters, heading 19 plus overflow storage). Test: tools/ps4cmp/d2online.py.
  - **To Do line on the adventure log page:** 61 of 172 texts ran off the page on the right. The PS4 narrows this line to 600 px (0x8dac46), the Switch had no limit; the text call is a tail jump (0x8dc738), which the earlier audit could not see. Now as on the PS4. Test: tools/ps4cmp/d2todo.py.
  - Open: other one-line texts with a width limit on the PS4 and none on the Switch: 24 text calls certain, 28 to be checked, 26 whose Switch function is not identified (tools/ps4cmp/d2gap.py). 504 DQH2 rows still have hand-made line breaks, 79 of them in the battle balloon, so some lines break early ("Ye dare stand in ma way...? Ye've / some nerve").
- **test_26a, Undub edition, seen in Eden (27 Dec 2026):** about 37 minutes, DQH2 from the 2:42 save through Greena Pastures and the merchant battle to Accordia. "Moustachioed Merchant" plate, all dialogue, movie subtitles, notices, priest, quest counter, accolades, costume notices and equipment screens complete. Found: the two defects above.
- **test_26a (27 Dec 2026):** test patch with builds 31 and 32 (the next two points), program only, for Undub and Dub. Text files identical to test_24a and test_25a. Its installer replaces test_25a, test_24a or test_23a; undo goes back to v1.22.
  - Seen in Eden (Dub edition, 14.5 minutes, no graphics crash): DQH2 Control Method, both descriptions on two lines inside their boxes; the plate of "Moustachioed Merchant" is wider with the name clear of both rings, short names (Desdemona, Teresa, Lazarel) as before; monster, weapon and To Do texts complete. Not seen: story summary panels, multiplayer menu help, the name label 0xac19ac; the Undub edition was not run with test_26a (the program file is the same for both editions).
- **After test_25a, part 2 (source only, internal program build 32, no test patch built, not seen in game):** the name plate of the DQH2 battle balloon (0xabf3d4) grows with the name as on the PS4 (0xb1f680): the name is measured at 36 px; from 250 px on the plate is that width + 48 and the name is centred in it. Before, the plate was always 288 px: "Moustachioed Merchant" reached the rings, "Toughie with an 'Eart of Gold" ran over both ends. 26 of 127 speaker names get a wider plate, all have at least 18 px on both sides; the other names are unchanged. Test: tools/ps4cmp/d2plate.py.
- **After test_25a (source only, internal program build 31, no test patch built, not seen in game):** five DQH2 windows that wrap their text on the PS4 were missing from the wrap table (`tools/dqh2_ps4text/tab.c`). Since test_23a their text has no hand-made line breaks any more, so it was drawn on one line.
  - Control Method (0x900ccc, 600 px, two lines): text ran out of the box on the right. Seen in Eden with test_25a.
  - Story summary panels (0x935ef0 and 0x96ca6c, 690 px): 64 of 69 summaries were squeezed into one line. Now one to four lines (the Japanese has up to five).
  - Multiplayer menu help (0x983c10, 480 px) and a name label (0xac19ac, 200 px, long names in two rows as on the PS4).
  - Checked with the real builder in a CPU emulator: all texts inside their windows; the 23 windows of build 30 draw the same quads (2,340 cases). Table entries are one word each now, because the code area was full.
- **test_25a, Dub edition, seen in Eden (27 Dec 2026, about 21 minutes, no crash):** DQH1 up to the first fight, DQH2 up to the duel. Movie subtitles follow the Dub times; a three-line message in the DQH2 balloon is complete. Speech recognition on five movies finds the English words at the subtitle times. Same open point as Undub: DQH2 Control Method (fixed in build 31).
- **test_25a seen in Eden (27 Dec 2026, Undub, about 25 minutes, no graphics crash):** DQH2 battle balloon with frame, portrait and name plate in place, letters at full width (TT-20340 on two lines), three rows shown and scrolled correctly, merchant gauge not covered.
- **test_25a (27 Dec 2026):** test patch with the DQH2 balloon change listed under "After test_24a" below (program build 30, Undub and Dub). Text files identical to test_24a. Its installer replaces test_24a or test_23a directly; undo goes back to v1.22. Not seen in game yet.
- **After test_24a (source only, internal program build 30, no test patch built, not seen in game):** the DQH2 battle balloon (0x9a7cf8) has the PS4 size: 772x126 instead of 688x114, three lines instead of two, 2 px between lines instead of 6. Before, 226 of the 1,295 battle chatter lines were squeezed into two lines with narrow letters; now none. Text unchanged.
- **test_24a (27 Dec 2026):** test patch with everything listed under "After test_23a" below (program build 29 and text, Undub and Dub). Its installer replaces test_23a directly; undo goes back to v1.22. Compared with test_23a the only changed wording is the four emptied rows; subtitles and their times are identical.
  - Seen in Eden (Undub, 22 minutes, no crash): battle balloon, "Quick Controls", weapon and shield descriptions and menu messages complete; no lone quote mark in either game. The balloon scrolls when text needs more than three lines. Not reached: DQH1 world map, shops, "from"/"x", Dub.
- **After test_23a (source only, internal program build 29, no test patch built, not seen in game):**
  - **DQH1 wraps its text itself, as on the PS4.** The PS4 version has a wrap width per window; 28 text calls and 11 measuring calls of the Switch version were matched to them (tools/namefmt/wrap1.h). Hand-made line breaks are undone just before the text is drawn and it is wrapped at the PS4 width. Breaks that belong to the text are marked with the colour code ESC R.
  - Fixes the defects seen in Eden with test_23a: battle balloon cut off on the right, "Quick Controls" with a hidden third line, weapon and shield descriptions with a fourth line (this one was already in v1.22), and menu messages that filled only half of the wide box.
  - Battle balloon (0x20d118) and one-line notice (0x20a14c) at the PS4 size: 748 instead of 664 wide with three lines, 704 instead of 576 wide.
  - "from" (TT-02608), "x" (TT-02630) and the opening quotes (TT-02634, TT-19732) are empty as in the PS4 files. Counts that showed "x3" now show "3".
  - Checked in a CPU emulator with the real code: all 5,217 dialogue lines fit in the dialogue window; all item, recipe, ability, trophy, settings and Control Method texts fit their panels. TT-09669 has four lines, at the PS4 width.
- **test_23a = internal build 28 + all text tables**, as an add-on for an installed v1.22 (tools/make_text_test.py). Checked outside the game only. Notes below that say "source only" or "not built" were written before it.
- **DQH1 dialogue box at the PS4 size** (1152x192 at x 384, was 896x192 at x 512; 44 instructions, build17.py section 9). 194 full PS4 dialogue lines needed a fourth line in the Japanese box, which its clipping area hides. All 5,217 dialogue lines were run through the game's dialogue function: at most three lines, all letters inside the text area.
- **Corrected before the build:** the copyright, streaming and online ID notices are spread over their rows again (PS4 wording; the whole notice in the first row would have covered the lines below); the "..." symbol is counted at its real width (two letters); 33 DQH1 messages with names broke one line too early because a width was rounded down.
- Open: TT-09669 (monster ally description) has four lines, others in that panel at most three.
- **Ryujinx crash fixed.** 15 added routines sat in the zero padding after the code (0xdc2440-0xdc2fa4). Ryujinx loads only the exact size of the code section, so they were missing and the game crashed on the way to the DQH2 title (jump to 0xdc2c00). Released v1.22 is affected (confirmed in Ryujinx 1.1.1403). The routines now live in code nothing calls (unused zlib helpers and the rest of the 0x8c1088 area); done in tools/dqh2_ps4text/build17.py, checked with chkreloc.py. Confirmed in Ryujinx (test_20a).
- **Eden graphics crash (Vulkan device loss) since test_18a: NOT fixed.** An earlier note here said it was fixed by enlarging the 2D vertex buffer (0xb9f6e0, 8,192 to 49,152). That was wrong; the change has been removed again. Tests on 25 Dec: the crash gets more likely the more 2D is drawn, also with v1.22's own text (every 2D piece drawn six times: 2 of 3 sessions crashed). No faulty data from the patch was found. Test PC: Intel N95 (driver 101.3677). The driver stays as it is (user decision, 26 Dec), so the solution has to come from the patch.
- **DQH2 boss bar name cut for moments ("Knight abe" in 1 of 7 screenshots): cause NOT proven, needs an in-game check.** An earlier note here said the name was drawn while it was being refreshed. That is wrong: DQH2 has one draw list that is emptied after drawing, so refresh and draw do not overlap (0x9de114, 0x90535c). Two real weaknesses of the extra letter storage were removed (it was released during every refresh; a copied window could take it away), but it is not known whether one of them caused the cut name. The storage pointer is now also cleared when DQH2 is left (its heap is destroyed). The change is in the general text code, so it applies to every boss and enemy. t12.py: all 294 DQH2 names complete through the real boss bar routine (182 are longer than its 10 letters), all 118 DQH1 names complete at every array size used. Emulator only.
- **DQH1: no text is cut by a fixed letter count any more** ("Adventur", "Please choose a n", "Camera S", "Control"). 147 of the 463 DQH1 text calls had room for 8 letters. DQH1 now uses the same extra letter storage as DQH2 (t10.py, t11.py: 603 overflowing texts drawn exactly like with unlimited room, texts that fit unchanged). Emulator only, not yet in game. The "*" after a name on the DQH1 name entry screen is the original game's mark for the next free letter, not an error; unchanged.
- **Misplaced English graphics (in every release that has these textures).** The PS4 English artwork was put into two Switch textures whose layout differs. The sprite rectangles in the executable now point at the artwork; no texture changed, nothing scaled. DQH2 battle atlas (entry 8769 texture 6): a piece of "Equipment" was drawn behind the enemy icon instead of the orange ring; "Skills", "Equipment", "Evac" labels. DQH1 world map (entry 5557): 64 place-name labels and one icon. All sprite tables of both games were compared with the PS4 tables (audit_sprite_rects.py); no other set is affected. Not yet in game.
- **In-game results of 26 Dec (test_22a).** Eden, English data: "Knight aberrant" complete in every sample over a whole fight; orange ring back behind the enemy icon; DQH1 headings "Adventure Log", "Please choose a hero.", "Control Method" and "Camera Settings" complete; skipping scenes in both games without a hang. Ryujinx 1.1.1403, exefs with Japanese data: starts, skip with No and Yes works.
- **test_22a with English data in three more emulators (26 Dec, one session each):** Ryubing 1.4.0 (10 min) and Citron Neo 9e4430cb6 (8 min): DQH2 up to the duel, whole knight battle, skip No/Yes, all text seen complete, no crash. Ryujinx 1.1.1403 (4.5 min): DQH1 start and menus, no crash.
- **Stray unit letters removed** ("t" after Types Defeated in DQH1, "T" in DQH2, and the point unit "P" in both). These four rows (TT-02550, TT-02621, TT-19669, TT-19678) are empty in the PS4 files; the patch had filled them with its own "types" / "P". Source only, text tables not rebuilt, not yet in game. The labels touching the Battle Records icons are the same on PS4 (same coordinates, letter size and icon size), so they stay.
- **DQH1 name entry prompts complete** ("Please choose a name for your hero.", "Enter a name for your oldest friend."): the draw list used the text length in bytes / 2, so only half of the letters were drawn (0x2ac32c). "Adventure Log" on the save list is centred on its plate (0x2b314c, 0x2b315c). Both confirmed in Eden.
- **Graphics device loss also without the patch.** Ryujinx 1.1.1403, DQH2 knight battle, Intel N95: ErrorDeviceLost with test_22a (4:11 after start) and with the unmodified game (2:51 after start), one session each. In Eden the unmodified game has not crashed in our tests, and the crash is more likely with more 2D drawing, so the patch can still make it more frequent there. Not fixed.
- **Cutscene skip freeze fixed** (both answers of "Skip event scene?"). The unmodified game freezes in Eden as well: a movie's audio output never plays again after a pause. The movie player now closes and reopens it on resume and never waits longer than 0.2 s for audio buffers when a movie is closed. Confirmed in game (test_19a).
- Name entry keyboard and typed name are shown without the automatic capital. Text storage is reused by texts that are redrawn, so headings drawn once ("Camera Settings") stay complete. Five more windows wrap at PS4 widths; four windows measure the wrapped text.
- `DQH_PS4BREAKS=1` in assemble_text.py: official DQH2 lines keep only the PS4 line breaks, no padding spaces; the unit rows TT-19669 and TT-19678 are empty as on PS4 (test_19a_text, not yet confirmed in game).
- **DQH2 text engine ported from the PS4 release** (tools/dqh2_ps4text, test patch test_18a; not yet confirmed in game). Replaces test switches DQH_S8, S9 and S10 and tools/dqh2_msgwin.py, which targeted the wrong code or only part of it:
  - No text is cut by a fixed letter count any more. The PS4 has larger letter arrays; here letters that do not fit a window's array go to extra storage that is drawn with it.
  - 18 windows and the dialogue window wrap at the PS4 widths and, where the PS4 does, narrow the letters in 2.5% steps to fit the PS4 line limit. Subtitles wrap at 85% of the screen.
  - First letter of item, monster and other names is capitalised when drawn, as on PS4.
  - Hero and cousin names: 12 letters (was 6) at normal letter width.
  - Title menu window has the PS4 width (484 px instead of 296); text size unchanged.
- **PS4 text rule:** every line that has official PS4 English is used exactly as in the PS4 releases (spelling, capitalisation, wording). Removed: the 233 shortened rows of fit_v116 that have PS4 text, the DQH1 title menu shortening ("New Adventure Log" / "Delete Log" are "Create Adventure Log" / "Delete Adventure Log" again), the forced capitalisation of belial/pazuzu, and the two trailing spaces on the DQH2 title menu labels. Switch-only lines keep the patch's own translation.
- **PS4 text used for every line that has it (26 Dec; source only, no text tables built, not seen in game).** All text tables of both games were compared with the PS4 files row by row (the Switch and PS4 tables have the same order apart from a few inserted rows). 262 lines changed, list: docs/PS4_Text_Changes_v1.23.xlsx.
  - Cutscene subtitles: 236 rows (DQH1 75, DQH2 161). Official lines that were never shown (e.g. "Someone...special?", "You bark... / You snap... / You bear your teeth and growl...") replace the patch's own wording. Where the PS4 leaves a row empty because one line covers several rows, the official line is repeated or split.
  - Other text: 25 rows, e.g. the Dragonlord's offer (TT-25534/25535, TT-25539/25540), two monster notes, five orb descriptions, five chat phrases, one notice (TT-21872 "Can't use MP!": the Japanese says MP is no longer used up). One Switch-only chat phrase (TT-26731) had another phrase's PS4 text and has its own translation now.
  - Not possible: 36 PS4 subtitle lines have no Switch row (extra lines, mostly for the other hero or a male/female hero); 30 messages where the PS4 inserts a name, item or plural form the Switch does not pass; 5 short exclamations that are empty on the PS4.
  - **Update 27 Dec, the 36 PS4 subtitle lines without a Switch row (source only, not built, not seen in game):** 29 are now added at their PS4 place (DQH1 12, DQH2 17; 3 of them use an existing row). The other 7 have no display time in the PS4 English table and are never shown there. Two more DQH1 lines are split off as on the PS4 ("Full steam ahead!", "Healix has shown us the way."). Lines for only the male or female hero carry the hero flag. New: tools/subtitle_events.py, translation/ps4_subtitle_events_v123.json; entries 58 (DQH1) and 122 (DQH2) are now in entries_needed.json, so step 0 (extract_entries.py) must be run again. ps4_exact_v123.json now has 503 rows.
  - **Correction 27 Dec:** besides the 30 messages above, up to 266 more messages lack a PS4 article, plural or he/she form ("You picked up Slime medal!"). Plan for all of them: docs/Names_and_Plurals_Plan.md.
  - **Names, articles and plurals as on the PS4 (27 Dec; source only, not built, not seen in game).** All 30 messages listed above, plus 254 more, now show the PS4 text with the right form: "A pair of iron fans, eh? I'll give you one gold coin.", "3 pairs of iron fans, eh?", "Alena is frozen!", "Carver clones himself!", "57% completed". New: tools/name_forms.py, tools/namefmt (routine in the program), translation/ps4_name_forms_v123.json, switch_name_forms_v123.json (25 names that exist only on the Switch, own forms), ps4_name_messages_v123.json. Text tables built with DQH_NAMEFORMS=1 (default) need the matching program patch; assemble_patch.py stops if it is missing.
  - Eight DQH2 dialogue lines always addressed the player as a woman ("milady", "Lady"); they now follow the character being controlled, as on the PS4. Fourteen more follow the chosen hero.
  - DQH1: two cutscene lines have separate wording for the male and the female hero, as on the PS4 (mv022, mv024). TT-03792 said "they already owns".
  - DQH2: sort names of "crystal shard" and "handmade medal" were those of other items.
  - **Dub edition: cutscene subtitles exactly as in the PS4 English version** (27 Dec; source only): whole sentences with the PS4 English times, because the voices are English. The Undub keeps the Japanese times. "What're you--!?" and "H-Hey, w-wait!" have no display time on the PS4 and are not shown in the Dub.
  - New source file translation/ps4_exact_v123.json (498 rows), highest priority in assemble_text.py.
- **Correction to the "PS4 text rule" entry above:** removing the 233 shortened rows only worked with the older translation table. With the v1.22 table (which already holds the shortened texts) they would have come back, together with "New Adventure Log" / "Delete Log" and the two trailing spaces. These 236 rows are pinned in ps4_exact_v123.json now; both tables give identical text (15,064 strings compared).
- Test switches (off by default, unverified in game): DQH_S8 draws the title menu labels "Create Adventure Log" and "Delete Adventure Log" at 40/48 size in both games; DQH_S9 gives the DQH2 boss gauge monster name 32 glyph slots instead of 12.
- Test switch DQH_S10 (off by default): DQH2 measurer counts line breaks (0x8b6518 -> 0x8b681c) and assemble_text.py no longer pads strings with one space per line break. Code-margin spaces (3 per escape code, for name expansion) stay.
- Known open: 232 rows now wrap to one line more than their Japanese box (mostly DQH1 entry 4); other fixed glyph-slot windows (monster-name windows, the 128-glyph message window) are not yet enlarged. See DQH2_CUT_OFF_TEXT_2026-11-24.md.

## v1.22 (2026-11-22)
- DQH2 title menu: the full PS4 labels "Create Adventure Log" and "Delete Adventure Log" touched the right border of the menu frame. The text is unchanged; each label now ends with two spaces (about 21 px at 1080p, the same as the left padding). The frame is sized from the longest label, so it grows by that amount and the right margin equals the left one. New source file translation/menu_pad_v122.json. Not tested in-game: if the frame does not grow, tell me and I will change the frame width in the executable instead.
- Healie / Healix (replaces the v1.20 rule): "Healie" is used only for Switch-only content (Ragnar's companion in his episode, "Call Healie", Ragnar's manual page). The 66 DQH2 rows that exist in the PS4 text are back to the official PS4 name **Healix** (story, subtitles, speaker names, "Hard-Hearted Healix"). The healslime nickname pools keep the official "Healie". translation/healie_name_v120.json now has only the 4 Switch-only rows it covers.
- Misaligned rows: DQH1 help-topic "お問い合わせ" (TT-03910) said "Controls"; it is now "Contact Us" ("Controls" belongs to 操作方法, TT-03911). The DQH2 chapter titles TT-15686/15688 were checked against the PS4 order and are correct.
- Ragnar's manual page: たたきつけ is "Throwdown" (the official name), not "Sword Slam". Texture NSW_dqh2_e8908_tex0.png redrawn.
- DQH2 hero select slot expansion, stages 2-4 (executable, tools/dqh2_slots.py; each step was tested in game as a separate test build):
  - Name-entry headings now show the full PS4 text: "Please choose a name for your hero." and "Enter a name for your hero's cousin." (the heading array grows from 20 to 40 glyphs for both prompt instances).
  - Hero select button guide shows the full PS4 labels "[X] Reset", "[R] Rotate" and "[L][R] Zoom Out/In" (each label array grows from 5 to 16 glyphs). Label widths with the full text are not yet checked in game.
  - Seven-letter names now display correctly everywhere in the hero select flow. Fixed two bugs of the v1.06 name patch: the first letter of a 7-letter name was drawn dark on the name-entry screen (the name quads overlapped the last quad of the on-screen keyboard's side-button array; they now live in their own array) and the 7th letter was cut off on the "Hero / Cousin" plate of the final confirm screen (the plate's name array had 6 slots; the plate is now split 7 role + 7 name quads).
  - The executable now also needs the stage 3 fix found in testing: the draw-list entry for the new label arrays was not counted, so the labels were blank in the first test build.
  - Removed the five overrides TT-19757/58 and TT-20194/95/96; the new text is in translation/ps4_full_v121.json.
- Not verified: other screens that show the hero name (in-game menus) may still be limited to 6 letters.

## v1.21 (2026-11-22) - stage 1 of the slot expansion (experimental, not tested in-game)
- DQH2 hero select: the Lazarel and Teresa descriptions now show the full PS4 English text ("A hot-headed young knight-in-training who'll stop at nothing to do what's right." / "A cool, collected young knight-in-training who leads with natural wit and talent."). The Switch executable drew them into a 42-glyph array; the PS4 uses 378. The executable patch (tools/dqh2_slots.py) allocates the hero-select object 0x3600 bytes larger, appends two 96-glyph arrays, copies an initialised glyph record into every new slot (and hides the old 42), draws into them, and registers them in the draw list. 4 patch sites plus a 0x14c-byte cave; checked with unicorn (tools/emu_tests/t_slots.py).
- Still shortened (next stages): the two name-entry prompts (20 glyphs) and the hero-select button guide (5 glyphs per label). See docs/DQH2_Slot_Expansion_Plan.md.
- New source file translation/ps4_full_v121.json (top text precedence). The two condensed rows were removed from translation/overrides.tsv.
- The Windows drag-and-drop wrapper `apply_patch_windows.bat` is now `apply_patch_switch.bat` (real Switch / Atmosphère layout); `apply_patch_emulator.bat` is unchanged. Both are now included in the release zips.
- Risk: this changes how the hero-select screen allocates memory and draws. If the game crashes or the descriptions look wrong on the hero-select screen, please report it.
- Dub edition: audio unchanged.

## v1.20 (2026-11-22)
- DQH2's healslime is **Healie** everywhere, not only in the Ragnar episode: 70 DQH2 rows changed, covering the speaker name shown above his dialogue (DQH2 entry 4 rows 3/19, entry 6 row 28), the monster "Hard-Hearted Healie" (entry 5 row 195), story text and summaries (entries 8, 17, 37, 38, 41, 42) and the cutscene subtitles (entry 917). DQH2 no longer contains "Healix".
- DQH1's healslime is **Healix**. One exception is kept on purpose: DQH1's random healslime nickname list (entry 79 row 3, げんきち) has the official PS4 name "Healie". It is a nickname option, not the character, and no replacement was invented.
- Removed the v1.19 known issue about the speaker name.
- The GitHub release is now three files: DQH_English_Undub.zip, DQH_English_Dub.zip and DQH_English_Source.zip (before: 8 and 22 split zips). The README lists every shortened text (short slots). docs/DQH_v1.17_… was renamed docs/Dub_Remaining_Japanese_Voice.md, and the old examples image docs/patch_condensed_v101.png was removed.
- Optional English HOME menu title and icon: homemenu/make_home_menu_files.py builds them from your own control.nacp and icon (English name "Dragon Quest Heroes Ⅰ・Ⅱ for Nintendo Switch", publisher "Square Enix", Japanese subtitle line removed from the icon). It can't be part of the mod folder, so applying it is a manual NSP repack; untested in-game.
- New source file translation/healie_name_v120.json (top text precedence, 70 DQH2 rows). Change list: DQH_v1.20_Healie_Healix_name_changes.csv.
- Dub edition: audio unchanged.

## v1.19 (2026-11-21)
- Ragnar's healslime companion in the Switch-only DQH2 Ragnar episode is now called **Healie** in all 31 lines that name him, his "Call Healie" skill (and its two upgrades) and Ragnar's manual page.
- DQH1's healslime (and, until v1.20, his DQH2 appearances outside the Ragnar episode) stays **Healix**, as in the official PS4 English. Yangus's official nicknames for him ("Bluey", "'Ealix") are unchanged.
- Documentation brought up to date:
  - README: install steps for the multi-part release zips of both editions, disk space, movie folders, installer options, test status, repository layout.
  - docs/TECHNICAL.md: v1.19 entry counts, text precedence and naming rule.
  - tools/README.md: the Dub and packaging steps.
  - docs/RAGNAR_BROGUE_STYLE.md.
  - `tools/fitchk.py` (text box checker) added.
  - The release zips now include the style guide and the v1.18–v1.19 translation files.
- Limitation (fixed in v1.20): the speaker name still read "Healix" in the Ragnar episode.

## v1.18 (2026-11-21)
- Ragnar McRyan now speaks in his DQ IV (DS) Scots brogue in both editions: all 151 of his Switch-only lines (the Ragnar episode, the Accordian girl's quest, his party talk and the Accordia/Ingenia story scenes): "tae", "o'", "ma", "noo", "aboot", "cannae", "wee", "bairn", "lassie", "Och", "Aye", "the mighty Ragnar McRyan".
- Ragnar's healslime companion (named Healie from v1.19) gets the official slime voice in his 44 Switch-only lines: goo puns ("goo-whiz", "by goolly", "don't goo"), "(slurp)", and an eager "sir!" when he plays the drill sergeant. (v1.18 called him Healix; v1.19 renames him Healie.)
- Every changed line was checked against its text box (0 overflows). Style reference: docs/RAGNAR_BROGUE_STYLE.md (DQ IV DS transcript, dragon-quest.org).
- Dub edition: audio unchanged from v1.17 (Ragnar's and Healie's voice clips are Switch-only recordings and stay Japanese).

## v1.17 (2026-11-18)
- New **Dub edition** alongside the Undub edition; both share one version number and the same text, graphics, font and executable patch.
  - PS4 English in-game voices for both games (DQH1 3,265 clips, DQH2 2,545 clips).
  - PS4 English battle shouts and short character lines: 163 rebuilt sound banks, 5,325 clips (DQH2 112 banks / 4,083 clips, DQH1 51 banks / 1,242 clips, including the DQH1 boss voice set).
  - English audio track of every story movie (93 movies), swapped into your own Switch movie files at install time.
  - Switch-only lines stay Japanese: Ragnar and Healie (146 DQH2 voice clips and their 2 battle-shout banks), 21 battle calls added on Switch inside otherwise English banks, and the movie EV41 (it keeps its English subtitles). List: docs/Dub_Remaining_Japanese_Voice.md.
- Undub edition: no content change from v1.16.
- Tools: `tools/dub/` (voice banks, wave banks, movie audio), `verify.py` checks either edition.

## v1.16 (2026-11-17)
- Textbox audit: every built string (30,843) was measured against its box with the patched font widths. Result: no line wider than its box, and no text with more lines than its box shows.
  - 255 lines that needed one line more than their box were reworded to fit, keeping their meaning and tone (mostly DQH1 town and camp dialogue, which shows 3 lines; also DQH1 accessory/quest help, DQH2 orb, skill and transformation descriptions, and DQH2 tips). List: DQH_v1.16_fit_changes.csv, data in translation/fit_v116.json.
  - Legal notices (DQH1 and DQH2): the first row of each notice held the whole notice (12–15 lines) on top of the rows below it, so text was duplicated and overflowed. Each row now holds only its own screen line; the DQH2 multiplayer notice likewise.
  - DQH1 letter sign-offs are one line, as in the Japanese ("Yours sincerely, The Stonecloud Postmistress", or just the sender when both don't fit).
  - DQH1 ally defeat cries (21 lines) are wrapped into their two-line balloon instead of running past it.
  - DQH2 one-line Japanese texts are no longer hand-broken; DQH2 wraps them at the real window width (word wrap since v1.10) or shrinks them to fit, so nothing is cut.
  - Windows whose rows all use one box type (DQH1 dialogue, objectives, letters, skill descriptions) allow as many lines as the longest Japanese text of that box.
- DLC text: "Received a costume for %s: %s." now has the character and costume in the right order (message 36/1377, shown when the unlocked Dragon Quest II costumes arrive). All unlocked DLC names, descriptions and claim messages were checked in the build: the DQ II costumes, the bonus ball and quicksilver key claims, and the 15 bonus weapons plus the builder's mallet.
- Tools: assemble_text.py records layout data (build/text_aud.pkl) for the audit.

## v1.15 (2026-11-17)
- Formatting matched to the PS4 English rules (docs/STYLE_RULES.md):
  - Curly single quotes ‘…’ replace double quotes, including around game titles.
  - Em dashes removed: "---" for placeholders.
  - "!?" instead of "?!".
  - "okay" instead of "OK".
- 6 executable system messages that had never been written in English (they didn't fit their space and showed in Japanese) are shortened to fit and now appear in English. These are the save-data, free-space and transfer messages, plus the Windows 8.1 notice.
- Full list in DQH_v1.15_format_changes.csv.

## v1.14 (2026-11-17)
- DQ Heroes II first-print serial-code bundle unlocked without the add-on: the Dragon Quest II hero costumes for Lazarel and Teresa, 3 bonus balls and 1 quicksilver key.
  - The executable now feeds the DLC manager a built-in add-on record at boot, so no add-on and no code are needed. This adds a cave at 0xdc2c00 and a hook at 0x804f8c (see tools/dqh2_dlc.py).
  - The "costume obtained" notice is shown only once.
  - The bonus balls and the quicksilver key are claimed at the Quester's Rest, like other delivered bonuses.
- Re-checked add-on content: the Switch build reads add-ons only through this one manager, and nothing else is gated by an add-on.
- Name capitalisation matched to the PS4 English: ordinary monster and item names in lowercase ("stone golem minion A", "boss troll", "cosmic chimaera", "monster medal"), as listed in DQH_v1.14_changes.csv.

## v1.13 (2026-11-17)
- Official PS4 English used for the open terms (17 lines, list in DQH_v1.13_changes.csv):
  - マホイミ = Addra ("Malroth casts Addra!").
  - 仲間の扉 = lightmaw (was "party door").
  - Maxi Malone's lines use his PS4 wise-guy voice ("kiddo", "see") instead of a "mojya" tic.
  - The float-o-copier's quick-chat lines use his PS4 echo ("Splendid, splendid!").
  - "super-high tension".
  - "Block Bonus with Swords".
  - "Your tension isn't high enough yet!"
  - "The monsters are cloaked in the Cover of Darkness!"
  - The weapon-fragment description and the skill-point hint now use the PS4 lines that have the same Japanese.
- The four unused map messages use the PS4 wording "receives a map to...".

## v1.12 (2026-11-17)
- All Switch-only text retranslated with Claude Opus 5.5 and then checked line by line by separate Opus reviewers against the Japanese (accuracy, terminology, style, control codes). 1,592 rows were reviewed: 1,419 Switch-only rows carry the reviewed text in `translation/opus_v112.json`; the other 173 are official PS4 lines re-paired in v1.11 and were kept unchanged.
- Terminology follows the modern (post-2004) official localisation: DQ Heroes / DQ Heroes II terms first, then the modern series terms. Examples: Maxi Malone (DQ Heroes II medal king), nightmaw, the Fault, Mt Neverest, Shrine of Scales, Camp Caliburgh, monster medal, aurora blade, Block (ぼうぎょ). The invented subtitle "Twin Kings and the Prophecy's End" was removed (the official English title is just DRAGON QUEST HEROES II).
- Accuracy fixes where earlier drafts dropped or invented meaning (monster encyclopedia entries, Healix tutorials, cutscene fragments, legal notices), and stray PS4 control codes removed from Switch-only lines.
- The 160 lines Fable 5.2 had done were included in the retranslation and review.
- Build: `assemble_text.py` and `exepatch.py` read `opus_v112.json`; it replaces the older `unused_en.tsv` drafts, while `overrides.tsv` (hand-set lines) still wins.
- Two executable strings ("Are you sure you want to quit?") shortened to fit their 36-byte slot.

## v1.11 (2026-11-15)
- Switch lines re-paired with the correct PS4 lines. A full read of the 14 re-pair batches (all 3,731 cutscene subtitle lines and 1,007 table rows whose automatic pairing looked disturbed) replaced wrong pairings with the right PS4 line, split a PS4 line over several Japanese rows where the Japanese was split, and merged PS4 lines where one Japanese line covers several. 1,584 rows now show different English.
- Switch-only lines and lines whose PS4 pairing said something else are translated from the Japanese (about 210 lines, written by Claude Sonnet 5.5; Fable 5.2 was rate-limited).
- "Belial" and "Pazuzu" are capitalised in all text.
- The 4,133 changed pairings are stored in `translation/pairfix.json` (id -> text, notation flag); `assemble_text.py` reads it after `overrides.tsv`, so hand-made overrides still win.
- No executable change.

## v1.10 (2026-11-13)
- DQH2 word wrap. In windows that use DQH2's wrap flag, a space now becomes a line break when the next word would not fit, instead of the engine splitting words mid-letter. Hand-placed breaks are kept; windows without the flag (they shrink text to fit) are unchanged. Emulator test on the real builder with 131 DQH2 strings: mid-word breaks 538 -> 14 (only words longer than a whole line), over-wide lines 467 -> 0.

## v1.09 (2026-11-13)
- DQH2: fixed the engine's glyph count (one instruction, `0x8b6518`). The text measurer skipped line breaks while the draw loop counted them, so a string with n line breaks lost its last n characters ("...save slo"). v1.07's trailing-space workaround is kept as a margin.
- DQH2 word wrap is not changed yet; DQH2 strings still use their hand-placed line breaks.

## v1.08_Undub — 2026-11-12

DQH1 word wrap (executable change only; the text data is the same as v1.07).

- **English no longer breaks in the middle of a word in DQH1.** The DQH1 text measurer (0x15dcb8) and glyph builder (0x158db4) already wrap text at the box width, but with the Japanese rule: a line may break after any character. English words were therefore split ("autosa-ve"). The PS4 release breaks at spaces instead (its layout routine checks the language and measures whole words). The Switch executable has only the Japanese branch. Now, for single-byte text, a line breaks only at a space, and only when the following word does not fit; the space at the break is dropped. Words wider than the box and all Japanese text still use the old rule. The measurer and builder use the same rule, so alignment and drawing agree.
- 394 bytes of new code in the zero padding after the PLT (0xdc2440), two 1-instruction hooks (0x15e1b4, 0x1591c0). The code is in `tools/dqh1_wrap.py` and was tested by running the real functions of the 1.0.3 executable under unicorn (`tools/emu_tests/`): 140 random English strings at several widths gave the same line count in the measurer and the builder with no split words, Japanese strings gave byte-identical output to the old code.
- Hand-placed line breaks in the text are kept for now, so this acts as a safety net: a line that is wider than the real box is broken at a space instead of in the middle of a word.
- Not changed: DQH2 has no wrap code to extend (see docs/TECHNICAL.md).

## v1.07_Undub — 2026-11-11

Text-box fixes (no executable change).

- **Cut-off strings fixed.** The game sizes a text object by counting glyphs but skipping line breaks, while the drawing loop spends a step on every character including the line breaks. In a string with n line breaks the last n characters were therefore never drawn (autosave notice: "...a single save slo"). Every wrapped string now carries n trailing spaces (plus a margin for colour/name codes), so the final words are drawn. This affects all multi-line English text in both games.
- **Right-hand margin.** Wrap width starts at 95% of the Japanese line width (was 98%) and is never widened past 96% of the widest Japanese line of that text column, so lines no longer end on the box border.
- **DQH1 title menu:** "Create Adventure Log" is now "New Adventure Log" and "Delete Adventure Log" is "Delete Log" (the frame cannot be widened; earlier width patches had no visible effect).
- Known limit: 623 of 25,739 rows still need more lines than their box shows (up from 497 because of the wider margin); these are the next to be shortened.

## v1.06_Undub — 2026-11-07

- **Player names can have 7 letters** in both games (the Japanese editors stopped at 6). The name field of each editor draws its letters from an array of 6 glyph quads that sits inside the object between other arrays, so the arrays were rearranged rather than just raising the limit. DQH1: the 7 name quads now live in the last 7 (unused) cells of the 120-cell keyboard grid; the slot count, full-name test and cursor limit are 7. DQH2: the keyboard's side-cell array has 3 spare quads, so the name array starts one quad earlier and holds 7; the glyph capacity, placeholder count, length limit and cursor clamps are 7. 29 new executable patch sites (see `tools/exepatch.py`).
- Not changed: other screens that show the hero name (menus, battle) keep their own limits, so a 7-letter name can still be shortened there.

## v1.05_Undub — 2026-11-03

Fixes the hard crash that made v1.01–v1.04 unplayable past the opening cutscenes, plus two layout fixes.

- **Crash fix (confirmed in Ryujinx):** after the DQH1 opening cutscene and on the DQH2 loading screen after character selection the game crashed inside its zlib decoder (`CZlibDecoderTask::Exec`). Cause: entries that the original `LINKDATA.IDX` stores uncompressed (flag 0: the text tables, and most replaced textures) were being written back compressed with flag 1, which overran the game's decode buffer. They are now written uncompressed with flag 0, like the originals; only originally compressed entries are KT-compressed. The re-encoded movies, the subtitle tables and the executable patch were all ruled out by single-mod tests. The movies stay opt-in (`--english-movies`) only because they are large.
- **DQH1 title menu:** the menu frame, its rows and the highlight bar are wider (frame 312 → 336 px, rows 296 → 320) so "Create Adventure Log" / "Delete Adventure Log" sit inside the frame (executable patch at 0x1adb54, 0x1adb70, 0x1adb88).
- **Smaller English font:** English letters are drawn at 80% of the Japanese font size, and the width tables are scaled to match, so the same text takes about 20% less room. This is the main fix for English text running out of boxes and being cut off.
- **Message-box wrapping:** each string is wrapped just inside the width of its own Japanese text (98%). A box shows only as many lines as the Japanese used (3 when the Japanese used 2 or 3), so when the English needs more lines the limit is widened step by step, up to the widest Japanese line of the same column (23 em at most). Rows that still need more lines than the box has: 497 of 25,739 (1.9%), mostly long DQH1 dialogue; these need shortened translations.
- **English opening and prologue movies are installed by default again** (`--no-english-movies` skips them). The prophecy text at the start of DQH2 and the opening credits are part of the video picture, so with the original movies they stayed in Japanese. They were wrongly suspected of the crash.
- Version label and manifest now read `1.05_Undub`; the Eden emulator note in the README explains why Ryujinx is recommended.

## v1.04_Undub — 2026-11-02

This release is the **Undub** edition: the original Switch cutscenes with their Japanese voices, plus English subtitles. (A Full edition with the PS4 English dub is planned separately.)

- Cutscene subtitles checked: every line of the DQH1 table (entry 101, 1,749 lines) and the DQH2 table (entry 917, 1,982 lines) has final English text. None is blank, still Japanese or left unchanged, and the tables in `data/` are byte-identical to the verified build. The 16 lines of the Switch-only DQH2 movie EV41 (table rows 484–499) are among them.
- Movies keep the Japanese audio in every edition of this release. The three picture replacements from v1.03 (the two openings and the DQH2 prologue) still carry the Switch audio.
- **Menu labels:** short labels such as "Create Adventure Log" are no longer wrapped onto a second line (it overlapped the next menu item).
- **Subtitles:** long English subtitles are split into two balanced lines of at most 1075 (DQH1) / 1170 (DQH2) width units, because single lines were wider than the screen and clipped at both edges.
- Version label and manifest now record the edition (`"variant": "Undub"`). Text tables changed only as listed above; graphics are unchanged from v1.03.

## v1.03 — 2026-11-02

- DQ Heroes II title-screen logo: now the PS4 English logo, without the Japanese subtitle (双子の王と予言の終わり). It was stored in compressed sub-entries (dqh2 entry 906) that the earlier texture scans skipped.
- DQ Heroes I stage-title, battle-objective and tutorial banners (dqh1 entry 5571): 176 images replaced with the PS4 English versions, for example "The Stonecloud", "Defeat the dragon!" and the character introductions. The tutorial image that shows a Switch button is kept.
- Three DQ Heroes I stage banners that are still Japanese in the PS4 data were rebuilt in English from PS4 banner letters: "Battle for Downtown Arba", "A Giant Appears!!" and "The End of a Friend?" (official event title). See docs/d1_banners_translated.png.
- DQ Heroes II battle effect: the mock DQ message window in Kiryl's Thwack effect (クリフトは ザラキを となえた! しかし きかなかった!!) now reads "Kiryl casts Thwack... but it doesn't work!", the official PS4 texture (dqh2 entry 192, sub 280).
- DQ Heroes I battle effect: the same Thwack message window in DQ Heroes I (dqh1 entry 4282, sub 39) now uses the official PS4 English texture.
- DQ Heroes I: the counter words 枚/こ/匹 after numbers are removed (they were only removed in DQ Heroes II before).
- Opening movies: dqh1/movie/mv002.mp4 and dqh2/movie/OPEN.mp4 had the staff credits and the Japanese logos burned in. They now use the PS4 English pictures (English credits and logos), re-encoded to the Switch movie settings with the Switch audio.
- DQ Heroes II prologue movie (dqh2/movie/PROLOGUE.mp4): the Japanese prophecy text is replaced by the PS4 English movie ("Should ever wicked war resume…"), re-encoded to the Switch format with the Switch audio.
- The installer now also unpacks whole replacement files from data/loose/ (zlib-compressed parts, checked with SHA-256).

## v1.02 — 2026-11-02

- Graphics now taken from the PS4 English versions: KOEI TECMO logo (launcher, DQ Heroes I and II), DQ Heroes I quest cards on the title menu and battle-results labels, DQ Heroes II "To Do", "Monster Minions"/"Chat" (Switch button icons kept), "Confirm" and battle-results labels.
- 1,376 more text cells translated from the PS4 data: DQ Heroes II short vocation names, alternate skill names and the name-sort keys (lists now sort by English name, as on PS4).
- Japanese counter suffixes (枚, こ, 匹) removed after numbers.

## v1.01 — 2026-11-01

- Fixed thin, widely spaced English letters in DQ Heroes I and in some DQ Heroes II screens: both glyph builders in the executable now draw ASCII letters at full width for every caller.
- Fixed text running out of message boxes: lines are now wrapped to each string's own box width instead of the widest box in the table.
- English name-entry keyboard in both games (replaces the kana grid). DQ Heroes I now stores names one byte per letter, so default names display correctly (Luceus, Aurora).
- Fixed misaligned strings: Yes/No prompt that showed "Sell", button labels, a missing `%s`, and the empty adventure log slot ("Unused", the official PS4 text).
- Translated the launcher Yes/No prompt.
- Graphics: DQ Heroes II hero-select banner ("Choose a Hero", from PS4) and the launcher and DQ Heroes II boot notices (same English notice as DQ Heroes I).
- Shortened a few DQ Heroes II texts that have a fixed glyph budget (listed in the README).

## v1.00 — 2026-11-01

First release.

- All in-game text in DQH1, DQH2 and the launcher is in English: 29,394 strings, using the official PS4/PC terminology.
- 188 lines translated or corrected for the Switch release:
  - 148 lines the PS4 data had left unused
  - 40 corrections to placeholders or misaligned rows
- 403 rebuilt textures: title screens, menus, button guides, boot notices, the versus score sheet and both staff rolls.
- The PS4 English font, with letter widths restored by an executable patch (update 1.0.3).
- An installer that builds Atmosphère and emulator mod folders from the user's own RomFS dump.
