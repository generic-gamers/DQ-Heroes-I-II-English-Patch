# Build tools

These tools build both editions; the current patch data are those of v1.26 (v2.00 delivers the same data in another way, see the last section). A normal update since v1.23 uses step 7b, not the complete pipeline. `VERSION` in `config.py` is shared; the edition comes from `DQH_VARIANT` (Undub, the default, writes `data/`; Dub writes `data_dub/`). The Dub-only steps are in `tools/dub/` (see its README); everything else is common to both.

These scripts produce `data/`, `data_dub/` and `exefs/` from the game files and the translation sources. Players don't need them. The installer in the repository root is enough to apply the patch.

A clean run of this pipeline reproduced the release files byte for byte up to v1.20 (the prologue movie is copied from `DQH_PS4/movie/`). v1.23 to v1.26 were made with step 7b from the release before.

## Setup

```
pip install -r tools/requirements.txt
```

Paths are set in `config.py` and can be overridden with environment variables:

| Variable | What it points to |
|---|---|
| `DQH_WORK` | working folder for caches and intermediate files (default `tools/work/`, which git ignores) |
| `DQH_ROMFS` | your extracted RomFS (base game + 1.0.3 update) |
| `DQH_MAIN` | the decompressed `main` executable of update 1.0.3, with segments placed at their memory offsets |
| `DQH_TT_XLSX` | the translation table workbook (`DQ_Heroes_I-II_Translation_Table.xlsx`) |
| `DQH_GFX` | folder holding `rows.json` and `Final_English_Graphics/` (the rebuilt English textures) |
| `DQH_PS4` | PS4 reference images: `ps4_47__0.png` (font atlas), `ps4_144__0.png`, `ps4_d2_391_0.png` (title menus), `d2_2957_1.png` (DQH2 logo), `d1_4997/` (DQH1 banners and `subs.json`), and `movie/PROLOGUE.mp4`, `movie/mv002.mp4`, `movie/OPEN.mp4` |
| `DQH_FONTS` | Philosopher TTF files (used for the DQH1 button guide) |
| `DQH_VARIANT` | `Undub` (default, writes `data/`) or `Dub` (writes `data_dub/`) |
| `DQH_DUB_WORK` | Dub only: the built voice banks (`dqh1_e6071_en.bin`, `dqh2_e186_en.bin`), `wavebanks/` and `movie/` + `movies.json` from `tools/dub/` |

None of these inputs are in the repository, because they come from the games or are large working files.

## Pipeline

Run the steps in this order from the `tools/` folder:

| # | Script | Output |
|---|---|---|
| 0 | `extract_entries.py` | reads the entries listed in `entries_needed.json` from your RomFS into `work/cache/entries.pkl` (run again for v1.23: two subtitle timing entries were added) |
| 1 | `fontpatch.py` | PS4 glyph strips for the Switch ASCII cells and the advance-width tables |
| 2 | `fontinject.py` | font atlases with the new strips (BC3) |
| 3 | `assemble_text.py` | translation table → Switch control codes → width-aware wrapping → rebuilt XL tables |
| 4 | `guide_d1.py` | DQH1 controller guide re-laid out on the Switch grid |
| 5 | `gfxbuild.py` | encodes the 597 English textures into their G1T slots |
| 6 | `exepatch.py` | width tables, quad-width instructions and executable strings → `exefs/<build id>.ips` |
| 6b | `namefmt/mk.sh`, then `dqh2_ps4text/build17.py` | the routine for PS4 name forms and the program patch that contains it (needed by the text of step 3) |
| test | `make_text_test.py OUT` | text add-on for an installed v1.22 (test patches; needs the v1.22 `data/` and `data_dub/` folders); must be shipped with the matching program patch |
| 7 | `assemble_patch.py` | KT-compresses the changed entries → `data/*.idx`, `data/*.add.NNN`, `data/manifest.json` |
| 7b | `assemble_from_release.py OLD NEW` | instead of steps 1, 2, 4, 5 and 7 when only text and program changed: takes fonts, graphics, voices and movies from the previous release's data folder; `verify_release.py` compares the result with an installed test patch. When pictures changed too, run `gfx_update.py OLD_DATA PICTURE_FOLDER ...` for the same edition first (v1.25: Manual_Switch_Buttons, Interface_Sheets, Battle_Labels); `verify_release125.py` checks text, fonts and pictures entry by entry |
| 8 | `verify.py`, `verify_text.py`, `verify_gfx.py` | round-trip checks (`verify.py` checks the edition set by `DQH_VARIANT`) |
| 9 | `package_release.py <out>` | the release zip `DQH_English_<Edition>.zip` (one per edition, set by `DQH_VARIANT`); `package_release.py --source <out>` writes `DQH_English_Source.zip`; `package_release.py --parts <out>` writes split zips of under 95 MB for transfers. For v1.x only; the v2.00 release folders are made by `v2/make_v2.py` |

For the Dub edition, run the `tools/dub/` steps first (see `tools/dub/README.md`), then steps 7–9 again with `DQH_VARIANT=Dub`. A text-only change needs steps 3 and 7–9 for both editions. A texture change also needs step 5.

Before building, check new or reworded lines against their text boxes with `fitchk.py edits.json` (needs `build/text_aud.pkl` from step 3). Each line must stay within its line cap and box width.

`preview_text.py` renders sample lines with the patched font metrics.

`make_opening.sh` builds `movie/mv002.mp4` and `movie/OPEN.mp4` the same way at the Switch's 1080p settings. `make_prologue.sh` builds `movie/PROLOGUE.mp4`: the PS4 English `PROLOGUE_EN.mp4` picture re-encoded to the Switch movie format (1280×720, H.264 Main 3.2, 750 frames) with the audio of the Switch `PROLOGUE.mp4` (the music is the same and lines up exactly).

`gfxbuild.py` also patches textures stored inside compressed sub-entries of a container (`SUBJOBS`): each sub-entry is decompressed, the texture replaced and the sub-entry recompressed with its own KT chunk size (0x40000).

## Modules

- `fillcols.py`: fills text cells the translation table does not cover (extra columns) from the PS4 cell at the same row and column → `translation/fillcols.json`.
- `kbpatch.py`: English name-entry keyboard (relocation addends of the kana grid tables) used by `exepatch.py`.
- `codes.py`: converts PS4 control codes (`\eF`, `\eI`, `\eG`, grammar codes `E0`–`EM`) to Switch notation and checks the printf placeholders.
- `textbuild.py`: parses and builds XL tables and containers, encodes text (cp932 for DQH1, UTF-8 for DQH2), measures widths and wraps lines.
- `kt.py`, `lib/ld.py`: compress and decompress KT chunked zlib.
- `lib/g1t.py`, `bc.py`, `bleed.py`: decode G1T textures, encode BC blocks and bleed alpha before compression.
- `lib/xl.py`: XL table type sizes.

`merge_release_parts.py PARTS_FOLDER Undub|Dub` merges older split zips (`..._partN.zip`) of one edition into the single release zip, for when the release zip has to be produced on another machine.

## HOME menu (optional)
`homemenu/make_home_menu_files.py` (repo root) builds the English `control.nacp` and icon from the user's own files. It is not part of the pipeline above and is not included in `apply_patch.py`; see the README section "Optional: English HOME menu title and icon".

## Character voice files (v1.18–v1.20)
- `translation/ragnar_brogue_v118.json`, `translation/healix_slime_v118.json` `translation/healie_name_v119.json` and `translation/healie_name_v120.json` are loaded by `assemble_text.py` ahead of every other source (see docs/TECHNICAL.md). Check new lines with `fitchk.py` before building.
- Ragnar's manual page (DQH2 entry 8908) is drawn by `compose_ragnar_v119.py` (in the graphics work folder) and picked up by `gfxbuild.py` from `$DQH_GFX/Final_English_Graphics/D2-07_Manual Switch-only pages/`.

### Since internal program build 36
- `fontpatch.py` also needs `ps4_d2_236_0.png` in the PS4 folder (font of the PS4 DQH2, LINKDATA entry 236; only source of the letters AE/ae). It writes `ext_dqh1.png` and `ext_dqh2.png`, the extra font rows with accented letters, and 192 letter widths per game. `fontinject.py` must run for every release that contains build 36 or later; `assemble_from_release.py` takes its font entries.
- `ps4kb/`: PS4 name entry keyboard (C and assembler; `gen_ext.py`, then `mk.sh /tmp/kb`). `namefmt/wrap1.c`: PS4 text widths of DQH1 (was `wrap1.h`).
- Build order of the program: `namefmt/mk.sh`, `ps4kb/mk.sh`, `dqh2_ps4text/mk.sh`, `dqh2_ps4text/build17.py` (reads `$DQH_WORK/build/ascii_widths.json`).

## Version 2.00: release without game data
Since v2.00 the repository and the release downloads hold no game data. `data/manifest.json` (Undub) and `data_dub/manifest.json` (Dub) list the changed entries; text is rebuilt from `translation/text_tables_<edition>.json` by `textlib.py`, everything else is downloaded by `apply_patch.py` from the public repository generic-gamers/dq-heroes-i-ii-english-patch-assets (branch v2.00, fixed commit 1c87ac9c2ce30ecd3ec1a3ccdaeccc8bf48390bb). `tools/v2/make_v2.py` makes both release folders and the asset store from a finished v1.x release (steps 1–7 above still build that release's data). The v1.x data (`data/*.add.*`, `data/loose/`, `data_dub/`) is in the history of this repository up to commit 4834fe4 (tag v1.25) and on the branch `release-1.26` (tag v1.26).
