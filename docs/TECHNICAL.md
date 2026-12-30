# Technical notes (Undub and Dub editions)

**Current state (v1.26 and v2.00, which build the same game):**

| | Undub | Dub |
|---|---|---|
| Changed entries: launcher / DQH1 / DQH2 | 6 / 70 / 145 (221) | 6 / 122 / 258 (386) |
| of these: text / graphics / font / voices | 61 / 157 / 3 / 0 | 61 / 157 / 3 / 165 |
| Changed text strings | 30,772 | 30,772 |
| Program patch | build 44 at 80% lettering, 37,381 bytes, sha256 `69dd502c06bf07c117786c5d51acee305fdbb3a33dad1084293b5a378d2226db` | the same file |

Four text entries differ between the editions (DQH1 58 and 101, DQH2 122 and 917: subtitles and their times). How v2.00 delivers the entries is described in the last section, "Version 2.00".
The sections below were written version by version and are kept. Where a later version changed something, a note says so; the newest notes are right below and in CHANGELOG.md.

Version 1.26 (2026-12-29): program build 44 at 80% lettering (tools/dqh2_ps4text/internal_44f80.ips), sha256 69dd502c06bf07c117786c5d51acee305fdbb3a33dad1084293b5a378d2226db. Same data as 1.25. New in build 44: the list window heading of both games is limited to its 16 letter slots (build17.py section 32; DQH2 0x8b7734, DQH1 0x1637ec), and the DQH2 manual lists have the PS4 width (section 33). Test: tools/dqh2_ps4text/t_listhead.py.

Version 1.25 (2026-12-29): program build 42 at 80% lettering (tools/dqh2_ps4text/internal_42f80.ips); 113 archive entries with new pictures (tools/gfx_update.py, tools/bcbest.py, tools/manual_switch, tools/battle_labels); Switch terms (translation/switch_terms_v125.json). DQH1 now has 70 (Undub) / 122 (Dub) changed entries, DQH2 145 / 258, launcher 6. bcbest.py keeps the texture blocks of the game where the picture is unchanged and otherwise takes the better of two encoders.

Version 1.24 (2026-12-28): the notes below were written for 1.23 and still apply. New in 1.24: program build 37 (tools/dqh2_ps4text/build17.py, internal_37.ips), the PS4 letter width table (tools/ps4_letter_widths.json), the PS4 keyboard and ten-letter names (tools/ps4kb), DQH1 width table and label limits (tools/namefmt/wrap1.c), accented letters with their own codes (tools/fontpatch.py). Details in CHANGELOG.md and tools/ps4cmp/README.md.

## Format
- LayeredFS: `atmosphere/contents/0100CD3000BDC000/romfs/{LINKDATA.*, dqh1/, dqh2/, dqh2/movie/PROLOGUE.mp4}` plus `atmosphere/exefs_patches/DQHeroes_EN/5C598E5025BF97BCEC69E67213B48503.ips` (IPS32, offset = memory offset + 0x100). Emulator layout: `mods/contents/0100cd3000bdc000/DQHeroes_EN/{romfs,exefs}`.
- Changed LINKDATA entries are appended (aligned to 0x200). Entries that were compressed in the original IDX (flag 1) are KT-compressed (zlib chunks of 0x80000); entries that were stored uncompressed (flag 0, e.g. text tables and many textures) MUST stay uncompressed with flag 0: record `[off, size, size, 0]`. Marking them compressed crashes the game's zlib task (buffer overrun). They are appended after the original BIN end, aligned to 0x200. The new IDX points at them. `apply_patch.py` copies the user's BIN, appends `data/<arc>.add.NNN` (split into 25 MB parts) and writes the new IDX. It checks the SHA-256 of the original IDX and the BIN size first. Update 1.0.3 does not touch the IDX, so the patch works on base or updated files.
- Counts (v1.19; see the table at the top for the current ones): Undub dqh1 68 entries (+59.3 MB), dqh2 144 (+126.5 MB), root 6 (+8.9 MB); Dub dqh1 120 (+348.8 MB), dqh2 257 (+433.8 MB), root 6 (+8.9 MB). The patched BINs are each under 4 GiB, so they are FAT32-safe.

## Archive formats
- `LINKDATA.IDX` is an array of `<QQQQ` records: offset, size, compressed size, compressed flag.
- Compressed entries use KT chunked zlib: a header of chunk size, count, total and per-chunk sizes, then zlib chunks of 0x80000 bytes, each aligned to 0x80.
- Text tables are `XL` tables (`XL\x13\x00`: column types, rows, then a string pool) inside offset/size containers.
- Textures are linear G1T (platform 0xA) in BC3, BC1 or RGBA8.

## Text
- `assemble_text.py`: TT rows → `codes.convert` (PS4 → Switch control codes) → width-aware wrap → XL/container rebuild. 29,394 strings changed (early versions; 30,772 in v1.26), with 0 placeholder mismatches.
- `text/overrides.tsv` holds 40 fixes; rows starting with `*` are retranslations of misaligned PS4 rows. `text/unused_en.tsv` holds 148 rows whose PS4 text was "Unused". All 188 were written into the TT workbook, marked as Claude translations.

## Font (PS4 font)
- `fontpatch.py`/`fontinject.py`: PS4 glyphs are squeezed into the ASCII strip cells (dqh1 13 y=2016, dqh2 55 y=2012, root 2 y=2012).
- `exepatch.py` widens the quads back:
  - DQH1 fmov 0.5 → 1.0 (7 sites)
  - DQH2 24.0 → 31.0 (51 sites)
  - shrink path 0.5 → 0.875 (3 sites)
- `m_ascii_dw` width tables are rewritten from PS4 metrics.
- Unused ASCII slots are remapped to ‘ ’ é ü â ø Ü è ñ ê à. (Up to v1.23. Since v1.24 these letters have their own codes and font cells, and the widths come from the PS4 programs' own table.)

## Graphics
- `gfxbuild.py` encodes 597 textures (BC3/BC1/RGBA8, linear G1T) with etcpak. 181 of them sit inside KT-compressed sub-entries of count containers (dqh2 906: title logo; dqh2 192 sub 280: Thwack message-box effect, from PS4 2952 scaled 1024×256 → 512×128; dqh1 5571: 179 stage/objective/tutorial banners). dqh1 4282 sub 39 (Thwack box, RGBA, uncompressed sub) is patched in place from PS4 DQH1 3736 sub 39. These sub-entries are decompressed, patched and recompressed with their own chunk size (0x40000), and the container is rebuilt with packed (offset, size) pairs. `bleed.py` fills transparent texels by push-pull before BC encoding, which removes dark fringes. Mean error is 8.1, and the worst cases (staff roll text) look visually identical.

## Verification done (state of the first versions)
All 207 entries round-trip. The installer was tested end to end on a synthetic RomFS (real IDX files, sparse BINs), and the installed entries decode identically. The IPS changes only the 61 code sites plus tables and strings. **It has not yet been tested on hardware or an emulator.** (Written for the first versions. Since then test builds and releases up to v1.25 plus program build 44 were run in emulators, mostly Eden; see "Known issues" in README.md. Still not tested on a real Switch.)

## Limitations
- Six PS4/PC-only executable strings in DQH1 have no room and stay Japanese.
- Name-entry keyboard is still kana. (First versions only; an English keyboard followed, and since v1.24 it is the PS4 keyboard with names of up to ten letters.)
- ç ß á ï fall back to plain letters. (Up to v1.23; solved in v1.24.)
- Gender lines use they/them; number lines always use the plural. (Up to v1.22; since v1.23 names, articles, plurals and he/she follow the PS4 forms, except about ten lines.)
- Box widths are estimated. (Up to v1.22; since v1.23 the PS4 window widths are used.)
- The HOME menu icon and title are not patchable by the mod: they live in the Control NCA (`control.nacp`: 15 language slots of 0x300 bytes, 0x200 name + 0x100 publisher, UTF-8; `icon_<Language>.dat`: 256×256 JPEG). The optional `homemenu/make_home_menu_files.py` (v1.20) builds the English NACP (AmericanEnglish and BritishEnglish slots) and icon from the user's own files; applying them needs an NSP repack and is untested.

## Cutscene subtitles

The story movies (`dqh1/movie/mv0NN_*.mp4`, `dqh2/movie/EVNN.mp4`) have no subtitles burned in. The game draws them from two text tables inside LINKDATA:

| Game | Entry | Lines | Encoding |
|---|---|---|---|
| DQH1 | 101 | 1,749 | cp932 |
| DQH2 | 917 | 1,982 | UTF-8 |

Both are translated by the normal text pipeline (`assemble_text.py`). Checks on the final tables and on the shipped `data/` (the shipped entries decompress to exactly the verified build): every row has English text, none is blank, still Japanese or unchanged. The tables hold no movie id, and the per-line parameter table (DQH2 entry 76, 36-byte records) has no timing or movie field, so lines cannot be assigned to movies from the data. The 16 lines of the Switch-only DQH2 movie EV41 are rows 484–499 of entry 917, found by transcribing the movie's Japanese audio and matching it to the table.

**Correction (27 Dec 2026):** the statement above that lines cannot be assigned to movies is wrong. The times are in separate tables: DQH1 entry 58, sub-table 47 (1,750 records) and DQH2 entry 122 (2,000 records, 1,982 used). Record N belongs to text row N and has 12 bytes: start and end (i32, 1/60 s from the start of the movie), movie number (u16), hero (0 male, 1 female, 255 both), one spare byte. The PS4 English tables are DQH1 entry 6236 with text entry 151, and DQH2 entry 7105 with text entry 398. The PS4 Japanese tables are identical to the Switch tables. DQH1 only moves forward through a movie's rows, so rows must be in time order. DQH1 has 1,750 used rows; row 1036 is empty on purpose.

`tools/subtitle_events.py` adds the PS4 lines that have no Switch row (`translation/ps4_subtitle_events_v123.json`). The tables keep their size: a row that only repeats the line before it is joined with that line, and the free row is used for the new line.

The Dub edition gets its own text and timing tables (`subtitle_events.dub_table`): the PS4 English rows with the PS4 English times. `assemble_text.py` writes them to `dub_subtitle_entries.pkl`, `assemble_patch.py` uses them only for the Dub.

The Undub edition ships no replacement story movies. The only replaced movies are the two openings and the DQH2 prologue (below), which keep the Switch audio. The Dub edition (below) takes the English track (track 1) of the PS4 movies. No English recording of the EV41 lines exists in the PS4 data.

## Movies

`dqh2/movie/PROLOGUE.mp4` has the prophecy text burned in. The patch ships it as a zlib stream in numbered parts (`data/loose/dqh2/movie/PROLOGUE.mp4.z.001`, `.002`; the installer unpacks and checks it), built by `tools/make_prologue.sh`: the PS4 English `PROLOGUE_EN.mp4` (1920×1080, High profile, two identical 5.1 music tracks) is scaled to the Switch format (1280×720, H.264 Main 3.2, ~9.3 Mbit/s, 750 frames, audio first, moov at the start) and muxed with the Switch file's own stereo track. The PS4 and Switch music match (envelope correlation 0.97, no offset). `LG30.mp4` (Dragon Quest 30th Anniversary logo) is already English and identical in size on both platforms.

The opening movies `dqh1/movie/mv002.mp4` and `dqh2/movie/OPEN.mp4` have the staff credits and the logo burned in. The PS4 `mv002_opening.mp4` and `OPEN.mp4` have the same edit (same frame count) with English credits and logos. `tools/make_opening.sh` re-encodes the PS4 picture to the Switch settings (1920×1080, H.264 High 4.1, 2 reference frames, the Switch bitrate) and muxes the Switch audio. They ship in `data/loose/` like the prologue.

**Status:** the post-opening crash in v1.01–v1.04 was caused by entries stored in the wrong format (see the flag-0 note above), not by these movies; fixed in v1.05 and confirmed in Ryujinx. The English opening and prologue movies are installed by default (`--no-english-movies` skips them).

## Textbox layout audit (v1.16)
- `assemble_text.py` writes `build/text_aud.pkl`: for every string, the wrap kind (`wrap`, `label`, `sub`, `engine`, `plain`), the Japanese and English text, the line cap, the widest wrap width and the column's widest Japanese line.
- Line caps: a box shows as many lines as its Japanese text (at least 3 when the Japanese uses 2 or more). In columns whose rows all appear in one box type (`SAME_WINDOW`: DQH1 entries 3 col 2, 4 col 0, 6 col 0, 7 col 2, 10 col 1) the cap is the longest Japanese text in that column.
- DQH2 one-line Japanese strings are left unbroken (`engine`): the DQH2 glyph builder wraps in windows with the wrap flag (word wrap patch, v1.10) and shrinks the text to fit elsewhere.
- `translation/fit_v116.json` holds 255 lines reworded to fit; it takes precedence over every other source.
- v1.16 audit result: 0 strings over their line cap, 0 lines wider than their box. Remaining notes: 45 single-word labels (mostly DQH2 multiplayer slogans and monster nicknames) are wider than the widest Japanese label of their column; DQH2 shrinks these, and DQH1 nicknames use the PS4 names.

## Text precedence and character voice (v1.18–v1.20)
- `tools/assemble_text.py` picks the English for each string in this order: `RAGNAR118` (below) > `translation/fit_v116.json` > `translation/overrides.tsv` > `translation/opus_v112.json` > `translation/unused_en.tsv` / `translation/pairfix.json` > the translation table.
- `RAGNAR118` is built from four files, later ones winning: `ragnar_brogue_v118.json` (151 Ragnar lines in his DQ IV DS Scots brogue), `healix_slime_v118.json` (44 lines of his healslime companion, slime voice) and `healie_name_v119.json` (31 lines that name the companion, renamed **Healie**, including the skill *Call Healie* and its upgrades, DQH2 entry 20 rows 542–544) and `healie_name_v120.json` (v1.20: every DQH2 row that named Healix, 70 rows, only; the DQH1 nickname row is left as the PS4 text).
- Naming rule (v1.22, replaces v1.20): "Healie" (Ragnar's DQ IV healslime companion) is used only in the Switch-only content: the Ragnar episode lines, "Call Healie" and its upgrades, and Ragnar's manual page. Every line that exists in the PS4 text keeps the official PS4 name "Healix" in both games (story, subtitles, summaries, speaker names in DQH2 entry 4 rows 3/19 and entry 6 row 28, the monster "Hard-Hearted Healix" in entry 5 row 195 and its fillcols cell). Healslime nickname pools keep the official PS4 "Healie" (DQH1 entry 79 table 7 row 3, DQH2 entry 49 row 25 column C3). The speaker-name rows are shared by the main game and the Ragnar episode, so the episode shows the speaker label "Healix". Yangus's DQH1 nicknames ("Bluey", "'Ealix") are kept. `verify_text.py`-time check: scan the built text for both names per game.
- Ragnar's manual page (DQH2 entry 8908, a 2048×2048 G1T texture) is redrawn with "Healie" by the graphics pipeline (`Final_English_Graphics/D2-07_Manual Switch-only pages/NSW_dqh2_e8908_tex0.png`).
- All changed lines pass the v1.16 box check (0 over their line cap or box width).

## Dub edition audio (v1.17)
- **Voice banks.** DQH1 LINKDATA entry 6071 and DQH2 entry 186 (KTSS, DSP-ADPCM) are rebuilt with the PS4 English clips: 3,265 of 3,265 (DQH1) and 2,545 of 2,691 (DQH2; the other 146 are Switch-only lines). Built by `tools/dub/voicebank.py`, `ktss.py` and `dspenc`.
- **Battle shouts and short lines.** These live in Koei Tecmo wave banks (one LINKDATA entry per character or set: header `u32 0x10, WBH offset, WBH size, WBD offset, WBD size`; `_HBW0000` and `_DBW0000` blocks). Switch uses KWBN (DSP-ADPCM, codec 0x90), PS4 uses K4HD (ATRAC9).
  - Switch sound *i*, subsound *j* = PS4 program *i*, tone *j* (checked on 193 of 195 sounds). The PS4 Japanese bank for each Switch bank was found by content (8 kHz fingerprints, correlation ≥ 0.9). The English bank is the Japanese entry +379 (DQH2) or +350 (DQH1).
  - `tools/dub/dub_wavebanks.py` decodes both PS4 banks (vgmstream), takes each English tone (the PS4 decode leads by 256 samples; trailing silence trimmed), re-encodes it to DSP-ADPCM and rebuilds the Switch bank with `tools/dub/wavebank.py` (`rebuild_kwbn`; streams that share data stay shared; an unchanged rebuild is byte-identical for all 305 DQH2 banks). Tones whose English and Japanese audio are identical (sound effects) are left alone.
  - Result: DQH2 112 banks, 4,083 clips; DQH1 51 banks, 1,242 clips. In the DQH1 monster/boss sets (PS4 5384–5503, English 5734–5853) only entries 5401 and 5425 differ between the releases; they are Switch 5787 and 5811. Stay Japanese (no PS4 counterpart): DQH2 Switch banks 8958 and 9241 (Ragnar and Healie), and sounds added on Switch inside other banks (no PS4 program). DQH1 5909–5911 are already English on both platforms.
  - Entries are stored as in the original (compressed only if the original was); `verify.py` checks them against the built banks.
- **Movies.** The English AAC track of each PS4 movie is stored as frames (`data/dub/**.dqha`) and swapped into the user's own Switch movie by the installer (`mp4audio.py`), keeping the Switch picture and container. Not changed: mv002, OPEN, PROLOGUE (replaced by the English-picture movies), LG30 and the staff roll (music only), EV41 (Switch-only).

## Hero-select slot expansion (v1.21, stage 1)
- The hero-select screen object (allocated at 0xa9ba24) is 0x551a0 bytes instead of 0x51b98. `dqh2_slots.py` appends two 96-quad arrays (obj+0x51ba0, obj+0x536a0). A cave after the constructors (hook 0xa9ba3c) copies the initialised panel quad (panel+0x120) into all new quads and sets the hidden flag on the old 42. The description draw (0xad6864) takes the array by panel flag (w24) and passes capacity 96. The draw-list registration of the panels (0xa9f474) gets two more entries. Test: `tools/emu_tests/t_slots.py`.
- Stages 2-4 (v1.22, all in `tools/dqh2_slots.py`, defaults on; switches DQH_S4..S7 exist for diagnostics):
  - Stage 2 (name prompts, two widget instances at obj+0x24b8 and obj+0x3b260): per-instance new array of 47 quads (40 heading + 7 name), after the 96-quad arrays. The instance is told apart by a marker word at obj+P_HDR, written by the init cave. The array is filled lazily from the constructed old heading quad 0 (the quads are constructed after the init hook). Draw-list range for the heading: 0xa75ad8/0xa75ae0/0xa75b20 (cave + immediates 0xb40).
  - Stage 2b (7-letter name quads): the v1.06 array at sub+0x1b30 overlapped the last quad of the side-button array (sub+0x19c8, 6 quads), which darkened the first letter. The name quads now live in the new block (hooks 0xaa7f10 builder base, 0xaa807c placeholder base, 0xa75c50 draw-list begin, 0xa75cbc count 7).
  - Stage 3 (button guide, fn 0xaa0030): three 16-quad arrays in one 48-quad block; the old 0x4a0 range shrinks to the 0x68 header element and the cave at 0xaa04cc appends one entry (it must recompute x9 = renderer+0xc0b0 because the original code has overwritten x9 with 0xc0b4 at that point).
  - Stage 4 (Hero/Cousin plate, fn 0xad68a4): role label capacity 8 -> 7 at plate+0xd0, name array moved from +0x310 to +0x2c8 with capacity 7; the plate's 14 quads are one draw-list range (0xa9ff10/0xa9ff94, 0x4c0 bytes) so no registration change.
  - Caves: stage 2 at 0xdc2780..0xdc2b68, stage 3 at 0xdc2d10..0xdc2dfc. Tests: tools/emu_tests/t_prompt.py, t_name.py, t_buttons.py, t_slots.py (Unicorn). Lesson: when the hook sits mid-function, the emulation test must preset the real register state.

## Names, articles and plurals (v1.23)

A message whose first byte is 02 is filled in by the routine in `tools/namefmt` instead of the game's print function. Both games enter it from their print function (DQH1 `0x14d3d0`, DQH2 `0x8a4c4c`). Message format: `tools/name_forms.py`. The forms of a name (a/an, the, plural, flags) are stored behind the terminating zero of the name in its own table cell, so lists read the same text as before; the routine finds them by comparing the name with the rows in `tools/namefmt/name_ranges.h`. DQH2 can also insert the controlled character (`@`) and test the chosen hero (`!`) without a value from the call. In DQH1 the routine breaks the lines itself, because the length changes with the name.

Test: `tools/namefmt/test_namefmt.py` runs the compiled routine with the built tables for every message, every name and the counts 1, 2 and 99, and compares ordinary messages with the unchanged program.

## DQH1: text wrapped by the game at the PS4 widths (27 Dec 2026)
`tools/namefmt/hook.S` replaces the first instruction of the DQH1 text builder (`0x158db4`) and of the measuring function (`0x15dcb8`). `wrap1()` in `namefmt.c` looks up the return address in `wrap1.h`; if it is one of the PS4 wrapping windows, the text is copied, soft line breaks become spaces, and it is broken at the PS4 width (letter widths scaled by the letter size of the window). The three speech windows share one call; their width follows from the box width: 1152 -> 992, 748 -> 644, 676 -> 480. All other calls get the text unchanged. Source of the widths: PS4 builder `0x197d50` with the wrap flag at state+0x48 (list: `tools/ps4cmp/map1.py`). Tests: `tools/ps4cmp/d1dlg.py`, `d1win.py`, `d1meas.py`.

## DQH2: battle balloon at the PS4 size (27 Dec 2026)
Five instructions in `0x9a7cf8` (only caller `0x9a75c8`), section 21 of `tools/dqh2_ps4text/build17.py`; PS4 function `0x9d0fe0`. The frame, portrait and visible area follow the box fields at +0x203c..+0x2048. Tests with the real open, update and draw functions: `tools/ps4cmp/d2run.py`, `d2all.py`.

## DQH2: list of wrapping windows completed (27 Dec 2026)
All 36 PS4 functions that set the wrap flag (state+0x28914) are accounted for. In `tab.c`: 28 draw calls. Handled elsewhere: message window 0x9a8700, balloon/dialogue 0x9a7cf8, subtitles 0x90b190. Notices 0x8d72f0 and 0x9a9e80 (box 960 wide): their text is spread over fixed rows. Hero select 0xad6880 keeps hand-made breaks (KEEP_WRAP). 0xa8b845 wraps only at the screen width. 0x9fcf40 (centred caption, 1632 px): no Switch counterpart found.
Four of the five windows added in build 31 use the second builder (PS4 0x8bb620, Switch 0x8c1080), which the first search did not cover.
Table entry = one word: (address - 0x800000)/4 in bits 12-31, width/2 in bits 3-11, lines in bits 0-2.
Tests: `tools/ps4cmp/d2five.py` (the five windows, old and new program), `tools/ps4cmp/d2same.py` (the other windows unchanged).

## DQH2: name plate of the battle balloon (27 Dec 2026)
Section 22 of `tools/dqh2_ps4text/build17.py`: two hooks in `0xabf3d4` (only caller `0x9ab450`), code behind the name routine in the unused area 0x151e7c-0x152f2c. PS4 `0xb1f944`-`0xb1fa5a`: name measured at 36 px (drawn at 24); below 250 px plate 288 and centre 156, otherwise plate = width + 48 and centre = plate/2 + 14. The plate is a nine-part frame, so the rings keep their shape.


## Version 2.00 (2026-12-29): release without game data
The release download has no archive entries, movies or audio. `data/manifest.json` lists, per archive (root, dqh1, dqh2), every changed entry in order: text entries are rebuilt by `textlib.apply_entry` from the user's Japanese entry and `translation/text_tables_<edition>.json` (container layout, per table cell the English string: readable text, or `{"hex": ...}` where the bytes are not valid text; cells with PS4 name forms contain NUL bytes, so a string runs up to the next string of the table; the two subtitle display time tables of each game are byte patches). All other entries are objects of the assets repository, stored exactly as they are appended to LINKDATA.BIN (KT-compressed or stored). The installer copies the user's LINKDATA.BIN, appends the entries at 0x200 alignment in entry order (KT-compressing the rebuilt text with chunk 0x80000, zlib level 9) and writes the new LINKDATA.IDX itself. With the zlib of CPython the result is the v1.26 file byte for byte; with another zlib the compressed sizes can differ, which only moves offsets (the text itself is checked by SHA-256). Objects: `objects/<first 2 hex>/<sha256>.NNN`, 25 MB parts; `objects.json` in the assets repository and `objects` in the manifest give the size and the SHA-256 of every part.
