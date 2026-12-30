<div align="center">

# Dragon Quest Heroes I・II — English Translation Patch

**Fan translation of the Japanese Nintendo Switch release**<br>
*ドラゴンクエストヒーローズI・II for Nintendo Switch* · title ID `0100CD3000BDC000` · **Patch version 2.00**

![Version](https://img.shields.io/badge/version-2.00-blue)
![Editions](https://img.shields.io/badge/editions-Undub%20%7C%20Dub-informational)
![Game update](https://img.shields.io/badge/game%20update-1.0.3-orange)
![Platforms](https://img.shields.io/badge/platforms-Switch%20%7C%20Ryujinx%20%7C%20yuzu--family-lightgrey)
![License](https://img.shields.io/badge/license-GPL--3.0-green)

[**Download**](https://github.com/generic-gamers/DQ-Heroes-I-II-English-Patch/releases/latest) ·
[Install](#installation) ·
[Known issues](#known-issues) ·
[FAQ](#faq) ·
[Changelog](CHANGELOG.md) ·
[Build from source](#building-from-source)

</div>

---

## About

This patch translates both games and the launcher into English. Wherever it can, it uses the official English text, terminology, font and graphics from the PS4/PC releases. Lines that exist only on Switch, or that were unused or misaligned in the PS4 data, are newly translated.

> [!IMPORTANT]
> No game data is distributed. The installer applies the patch to **your own dump** of the game, and your original files are never modified.

## Editions

Both editions share the same text, graphics, font and executable patch, and always have the same version number.

| | **Undub** | **Dub** |
|---|---|---|
| Patch version | 2.00 | 2.00 |
| Voices | Original Switch Japanese voices | PS4 English voices, both in-game and in cutscenes |
| Text and subtitles | English | English |
| Download | `DQH_English_v2.00_Undub.zip` (1.2 MB) | `DQH_English_v2.00_Dub.zip` (1.3 MB) |
| Downloaded while installing | about 670 MB | about 1.8 GB |
| Free disk space | about 8.5 GB | about 29 GB |

The release has two files, one per edition; you need only one of them. The source code and build tools are in this repository (the "Source code" files that GitHub adds to a release hold the same).

<details>
<summary><b>What the Dub edition replaces</b></summary>

- The in-game voice banks of both games.
- 163 battle-shout and short-line sound banks (5,325 clips).
- The English audio track of every story movie. The installer swaps this audio into **your own** Switch movie files, so the Switch picture and file layout are kept.

Voice lines recorded only for the Switch have no English recording and stay Japanese:

- Ragnar's and Healie's lines;
- about 20 added battle calls;
- the movie EV41.

The full list is in [docs/Dub_Remaining_Japanese_Voice.md](docs/Dub_Remaining_Japanese_Voice.md).
</details>

## Features

| Area | Details |
|---|---|
| **Text** | 30,772 strings in the text tables of DQH1 and DQH2, plus the launcher texts and system messages in the program. This covers menus, UI, story, battle messages, items, skills, monsters, help, the encyclopedia and the staff roll. |
| **Terminology** | The official PS4/PC English names and terms are used throughout. |
| **Graphics** | More than 600 textures, including: <br>• title screens and logos<br>• menu labels<br>• DQH1 stage-title, objective and tutorial banners<br>• button guides and boot notices<br>• the versus score sheet and both staff rolls<br>The Switch button icons are kept.<br><br>**Since version 1.25:** the manual pages show Switch buttons too. |
| **Cutscenes** | All 3,731 subtitle lines are translated (1,749 in DQH1, 1,982 in DQH2). The game draws them from its text tables, so none are burned into the movies.<br><br>The English opening and prologue movies are installed by default, because their credits, logo and prophecy text are part of the picture. |
| **Font** | The PS4 English font. An executable patch restores the PS4 letter widths and spacing.<br><br>**Since version 1.24:** every letter uses the width from the PS4 programs' own width table, and accented letters, curly quotes, ♪ and ♥ have their own places in the font. |
| **Name entry** | An English keyboard (A–Z, a–z, digits, punctuation and accented letters). Names could be up to 7 letters long (up to version 1.23).<br><br>**Since version 1.24:** the PS4 keyboard (capitals, accented capitals, small letters, accented small letters, back and OK; no digits, as on the PS4) and names of up to 10 letters. |
| **Characters** | **Ragnar McRyan** (Switch-only, DQH2) speaks in his DQ IV (DS) Scots brogue.<br><br>His healslime companion **Healie** talks in the official slime style ("goo-whiz!", "(slurp)") and has the skill *Call Healie*. The name Healie is used only in this Switch-only content (Ragnar's episode, *Call Healie*, Ragnar's manual page). Every line that exists on the PS4 keeps the official name **Healix** in both games. (The PS4 nickname lists for healslimes also contain "Healie".) See the [style guide](docs/RAGNAR_BROGUE_STYLE.md). |

The newly translated lines were written by **Claude (claude-opus-5-5)**. They include three DQH1 stage banners that are still Japanese in the PS4 data ([before/after](docs/d1_banners_translated.png)).

## New in version 2.00

- **The download holds no game data.** The release zip has the installer, the program patch and the English text as text tables (`translation/text_tables_<edition>.json`, 30,772 lines). The installer rebuilds the English text files from your own Japanese files.
- **Graphics, font, voices and movie data are downloaded while the patch is built**, from the public assets repository [dq-heroes-i-ii-english-patch-assets](https://github.com/generic-gamers/dq-heroes-i-ii-english-patch-assets) (branch `v2.00`; the installer downloads from its fixed commit `1c87ac9c2ce3`). Every part is checked against its SHA-256 checksum. Finished parts are kept in the folder `downloads/`, so a second run or a broken connection does not start the download again. Undub downloads about 670 MB, Dub about 1.8 GB.
- **No internet on the computer that builds the patch?** Download the assets repository yourself (clone its branch `v2.00`, or download that branch as a zip) and run the installer with `--assets <folder>`. `--download-only` downloads and checks everything first, without a RomFS.
- **The patched game is the same as v1.26**, byte for byte: same text, graphics, font, voices, movies and program patch (build 44).

## New in version 1.26

- **Fixed: DQ Heroes II manual crash.** In version 1.25 the sections "Returning Characters", "Actions and Controls", "Preparing to Venture Forth", "Shops and Facilities" and "Setting Out on an Adventure" stopped the game. They open now, with the complete headings.
- **DQ Heroes II manual lists have the PS4 width**, so "Getting Fired Up/Evading Attacks" and "The Armourer and the Orb Seller" fit their box.

The full list is in the [changelog](CHANGELOG.md).

## New in version 1.25

- **Manual and action pages with Switch buttons and wording:** 87 pages in both games and two DQ Heroes II tutorial pictures no longer show PlayStation buttons or services.
- **Graphics:** the last labels that were still Japanese are in English. The online play sheets (DQ Heroes II), the KOEI TECMO logo and the loading, connecting and saving labels have their right colours; missing icons on a DQ Heroes I sheet are back; "Level Up!" is no longer cut off. Unchanged parts of the interface sheets keep the picture quality of the game.
- **Text boxes:** the DQ Heroes I hero descriptions no longer run off the screen; long names fit the name plates and save lists; the camera and settings help box has the PS4 size.
- **Text:** 33 lines name the Switch services and features instead of the PlayStation ones; one wrong battle message and four item names corrected (DQ Heroes II).

The full list is in the [changelog](CHANGELOG.md).

## New in version 1.24

- **Letter widths and spacing of the PS4:** every letter uses the width from the PS4 programs' own table (the space between words is wider than before).
- **Name entry as on the PS4** in both games: the PS4 keyboard, names of up to 10 letters, the PS4 name box.
- **Accented letters and curly quotes** have their own letters in the font and in the text, as on the PS4 (before, some stood in for other symbols).
- **DQ Heroes I text breaks as on the PS4:** the game breaks the lines at the PS4 window widths; 66 one-line labels and the seven shop, bag and mailbox sort labels are narrowed to the PS4 widths when they are too long. The title menu window has the PS4 size.
- **DQ Heroes II:** the hero select descriptions are wrapped by the game as on the PS4; no other line has line breaks that the PS4 text does not have, except four Switch-only lines.
- **Fixed:** an error in version 1.23 that wrote over a part of a DQ Heroes I battle routine (effect in the game not known; no DQ Heroes I battle was played with 1.23). Names typed in DQ Heroes I sentences were drawn at half letter width.
- **Known:** a name typed with an older version that contains an accented letter or a curly quote shows another symbol in 1.24.

The full list is in the [changelog](CHANGELOG.md).

## New in version 1.23

- **Every line that has official English text on the PS4 now uses it exactly**, including spelling and capitals. Names, articles and plurals follow the PS4 forms ("A pair of iron fans, eh?", "3 pairs of iron fans").
- **No text is cut off by a fixed number of letters any more**, in either game: menu headings, monster names, boss names, item lists.
- **Text windows work as on the PS4:** both games wrap text at the PS4 widths and narrow long names to fit. The dialogue box (DQH1) and the battle balloons (both games) have the PS4 size.
- **Crashes fixed:** the online name entry at the Quester's Rest (DQH2), and Ryujinx 1.1.x on the way to the DQH2 title screen. Both were in version 1.22.
- **Freeze fixed** when a cutscene is skipped. The unpatched game freezes there too in some emulators.
- **Subtitles:** 29 missing PS4 lines added. The Dub edition shows the PS4 English subtitles at the PS4 English times.
- **Graphics:** misplaced labels on the DQH1 world map and in the DQH2 battle display are in the right place.

The full list is in the [changelog](CHANGELOG.md).

## Requirements

- The **Japanese** game with **update 1.0.3** (main build ID `5C598E5025BF97BCEC69E67213B48503`). Text and graphics also load on 1.0.0, but the font fix, the English keyboard and the launcher Yes/No need 1.0.3.
- **Python 3.8+.** The installer uses only the standard library.
- **Internet access** while the patch is built (version 2.00 downloads the game data from GitHub), or a local copy of the [assets repository](https://github.com/generic-gamers/dq-heroes-i-ii-english-patch-assets) for `--assets`.
- A Switch running **Atmosphère**, or an emulator: **Ryujinx** (recommended) or a yuzu-family emulator.
- Free disk space: see [Editions](#editions).

## Installation

### 1. Dump the RomFS (base game + update 1.0.3)

<details>
<summary><b>Real Switch with Atmosphère (nxdumptool)</b></summary>

1. Install the game and update 1.0.3. To check the version, press **+** on the game icon.
2. Copy `nxdumptool.nro` to `sd:/switch/` and start it from the Homebrew Menu. For full RAM access, hold **R** while launching a game to open the menu.
3. Select *DRAGON QUEST HEROES I・II*. Choose the RomFS dump of the base application (*Program* → *FS section: RomFS*), set the base/patch option to the **1.0.3** update, and start the dump.
4. Choose where the output goes:
   - **SD card:** the dump goes to `sd:/switch/nxdumptool/`; copy it to your PC afterwards. You need about 7.1 GB free on the card (FAT32 is fine).
   - **USB host:** the dump is saved on your PC by nxdumptool's host app (`NCA FS\Extracted`).

Menu names vary a little between nxdumptool versions. Look for the RomFS / "NCA FS section" dump with the update selected.
</details>

<details>
<summary><b>Real Switch, then extract on a PC</b></summary>

1. Dump the base game and the 1.0.3 update as NSPs with nxdumptool.
2. Dump your console keys with Lockpick_RCM (it writes `sd:/switch/prod.keys`).
3. Extract the RomFS with Ryujinx or hactoolnet, as below.

> [!CAUTION]
> Keep `prod.keys` private. Never commit or share it.
</details>

<details>
<summary><b>Ryujinx</b></summary>

Install the game and the update, then right-click the game → *Extract Data* → *RomFS*.
</details>

<details>
<summary><b>hactoolnet</b></summary>

Extract the RomFS of the base NCA with the update applied (`--basenca`).
</details>

The dumped folder must contain `LINKDATA.BIN`/`.IDX`, `dqh1/LINKDATA.BIN`/`.IDX` and `dqh2/LINKDATA.BIN`/`.IDX`. It also needs these movie files:

- **Undub:** `dqh1/movie/mv002.mp4`, `dqh2/movie/OPEN.mp4` and `dqh2/movie/PROLOGUE.mp4`. You don't need them if you install with `--no-english-movies`.
- **Dub:** all of `dqh1/movie/` and `dqh2/movie/`. You don't need them if you install with `--no-dub-movies`.

### 2. Apply the patch

1. From the [latest release](https://github.com/generic-gamers/DQ-Heroes-I-II-English-Patch/releases/latest), download **one** edition: `DQH_English_v2.00_Undub.zip` or `DQH_English_v2.00_Dub.zip`. Don't mix editions.
2. Extract the zip into an **empty** folder.
3. Run the installer on your RomFS folder:
   - **Windows:** drag the RomFS folder onto `apply_patch_switch.bat` (real Switch) or `apply_patch_emulator.bat` (emulators).
   - **Any OS:**
     ```sh
     python apply_patch.py <RomFS folder> [output folder] [--emulator]
     ```

The installer:

1. checks that your files are the expected Japanese version;
2. checks that every file of the release is present;
3. downloads the graphics, font, voices and movie data from the [assets repository](https://github.com/generic-gamers/dq-heroes-i-ii-english-patch-assets) into `downloads/` and checks every part (parts already downloaded are not downloaded again), then rebuilds the English text from your own Japanese text files;
4. writes the mod to `DQHeroes_EN_mod/`, next to `apply_patch.py` unless you give an output folder.

| Option | Effect |
|---|---|
| `--emulator` | Write the Ryujinx / yuzu-family layout instead of the Atmosphère one. |
| `--no-english-movies` | Keep the Japanese opening and prologue movies. |
| `--no-dub-movies` | *Dub only:* keep the Japanese audio in the story movies. The English in-game voices are still installed. |
| `--no-exefs`, `--exclude GROUP` | Diagnostics only (`python apply_patch.py --help`). |
| `--download-only` | *v2.00:* only download and check the game data for this edition (no RomFS needed). |
| `--assets FOLDER` | *v2.00:* use a local copy of the assets repository instead of downloading. |
| `--assets-url URL` | *v2.00:* download from a mirror of the assets repository. |

### 3. Copy the mod

| Target | What to copy | Result |
|---|---|---|
| **Switch (Atmosphère)** | `atmosphere/` to the root of the microSD card | `atmosphere/contents/0100CD3000BDC000/romfs/…`<br>`atmosphere/exefs_patches/DQHeroes_EN/5C598E50….ips` |
| **Ryujinx** | `mods/` to the Ryujinx data folder (*File → Open Ryujinx Folder*) | `mods/contents/0100cd3000bdc000/DQHeroes_EN/{romfs,exefs}` |
| **yuzu-family** | `mods/contents/0100cd3000bdc000/DQHeroes_EN` to the game's mod folder (*right-click → Open Mod Data Location*) | `load/0100CD3000BDC000/DQHeroes_EN/{romfs,exefs}` |

Every file is under 4 GB, so FAT32 cards work. On Atmosphère, hold **L** while the game starts to play without mods.

**To uninstall,** delete the mod folders above. Save data is not touched.

## Optional: English HOME menu title and icon

The HOME menu reads the game's title and icon from its Control NCA, outside the RomFS and ExeFS that the patch changes. The patch therefore can't change them, and this step is **optional and manual**. `homemenu/make_home_menu_files.py` builds English versions from your own files (Python 3.8+, `pip install pillow numpy`):

```
python homemenu/make_home_menu_files.py control.nacp icon_Japanese.dat HomeMenu_EN
```

- Get `control.nacp` and `icon_Japanese.dat` from the Control NCA of your own dump (for example with hactool or nstool and your own keys).
- The output is `control.nacp` (American and British English: "Dragon Quest Heroes Ⅰ・Ⅱ for Nintendo Switch" by "Square Enix"; the Japanese entry is kept) and `icon_AmericanEnglish.dat` / `icon_BritishEnglish.dat` (the Japanese subtitle line removed, "for Nintendo Switch" centred under the logo).
- To use them, put the files back into the Control NCA and install the rebuilt NSP. That step needs your keys and is not part of this patch; it has **not been tested in-game**.

## Known issues

- **Testing, version 2.00:** the installer was run from start to finish with the data downloaded from GitHub. Its output is the same as that of version 1.26, byte for byte (Undub, and Dub without the story movies). Not run: the step that puts the English audio into your own story movies (its audio data is the same as in 1.26). The finished 2.00 mod has not been started in an emulator or on a real Switch yet.
- **Testing, earlier versions:** version 1.23 was tested as a series of test builds in emulators (mostly Eden, shorter runs in Ryujinx, Ryubing and Citron Neo): the first hours of both games, not the whole story, and not on a real Switch. The finished 1.23 files have the same content as the last test build. Not seen in the running game yet: most shops, the DQH1 world map, online play, the Switch-only lines whose line breaks changed, and the later Dub movies. Please report any crash or misplaced text.
  - Version 1.26: the manual fix was seen in Eden (Undub, with the 1.25 data): the five DQ Heroes II manual sections that stopped the game open, and the DQ Heroes I manual works. The finished 1.26 files were checked with the installer, not in the running game; the Dub edition, Ryujinx and a real Switch were not tried.
  - Version 1.25: the text box fixes were seen in Eden in a test build with larger letters. The finished 1.25 files were then run in Eden (Undub): logo, hero descriptions, long names, save list, settings help, the manual pages that were opened and the multiplayer pages are right. Not seen: "Level Up!", "Paused", the small round icons, "Attack 4", the online screens and the multiplayer agreement.
  - It was checked offline: every patched entry round-trips, text placeholders match the Japanese, every line fits its text box, and the installer was tested end to end.
  - In-game reports are still wanted for the DLC unlock, the Dub audio and the Ragnar episode.
- **Graphics crash in emulators (not fixed):** on some PCs the emulator can stop with a Vulkan "device lost" error (picture freezes at 0 FPS) at random times. It also happened with the unpatched game in Ryujinx; the patch may make it more frequent. Save often.
- **Online name entry (DQH2):** the name box was made for six letters, so the seventh placeholder star touches its edge. Seven-letter names fit. (Version 1.23 and older; since version 1.24 the box has the PS4 size and no stars.)
- **Shortened texts:** the system messages below are stored in the executable with a fixed length, so they are shorter than on the PS4. Everything else uses the full text.

<details>
<summary><b>List of shortened texts</b></summary>

**DQH2 hero select and name entry:** none. The hero descriptions, the two name-entry headings and the three button-guide labels use the full PS4 text (v1.22), because the executable gives them larger slots (since v1.22).

**Executable system messages** (the English didn't fit the space and had stayed Japanese):

| Message | PS4 English | In this patch |
|---|---|---|
| No DQH1 save data | There is no save data for "DRAGON QUEST HEROES: The World Tree's Woe and the Blight Below". The game cannot be started as it is. Create new save data? | No save data found for ‘DRAGON QUEST HEROES: The World Tree's Woe and the Blight Below’. The game cannot start. Create new save data? |
| Another user's save data | Save data belonging to another user was found. The game cannot be started with this save data. | Another user's save data was found. The game cannot be started with this save data. |
| Not enough free space | There is not enough free space on the hard disk. At least %s more free space is needed to start the game. Please quit the game and free up the required space. | Not enough free space on the hard disk. At least %s more is needed to start the game. Please quit and free up the space. |
| Japanese save transfer (offer) | You can transfer save data from the Japanese version. Your current save data will no longer be usable, but you can continue from where you left off in the Japanese version. The Japanese-version save data will remain as it is after the transfer. Transfer the save data? | Save data from the Japanese version can be transferred. Your current save data will become unusable, but you can continue from the Japanese version. The Japanese save data is kept. Transfer? |
| Japanese save transfer (not possible) | The Japanese-version save data cannot be used. The transfer cannot be performed. | The Japanese save data cannot be used. It cannot be transferred. |
| Quit the game (2 messages) | Quit the game. Are you sure? | Are you sure you want to quit? |
| Windows 8.1 notice (PC leftover) | Instability has been confirmed in the current environment (Windows 8.1 combined with an NVIDIA graphics card). To stabilise performance, some effects (particles) must be limited, or the game must be launched in Windows 7 compatibility mode. If you start the game as it is, some effects will be reduced. To launch in Windows 7 compatibility mode, change the setting in the configuration tool. | Instability has been found with Windows 8.1 and NVIDIA graphics cards. To stabilise the game, some particle effects must be limited, or it must run in Windows 7 compatibility mode. Starting now will reduce some effects. Set compatibility mode in the configuration tool. |
| DQH1 game title in three save-data strings (3 of 4 copies each) | DRAGON QUEST HEROES: The World Tree's Woe and the Blight Below | DRAGON QUEST HEROES |

</details>
- **Subtitle wording:** cutscene subtitles use the official PS4 English script, which was written for the English dub. Some lines therefore differ from what the Japanese voices say.
  - About 450 subtitle rows repeat the previous row's English, because the PS4 script sometimes covers two Japanese lines with one sentence.
  - Long subtitles are split into two lines.
- **Still in Japanese:** six DQH1 executable messages that only appear on PS4/PC.
- **Text limits:**
  - Up to version 1.23, ç ß á ï were shown as plain letters. Since version 1.24 they are shown with their accents.
  - Names, articles, plurals and he/she follow the PS4 forms since version 1.23. About ten messages still use a neutral form, because the Switch does not tell the text which character is meant.
- **HOME menu:** the title and icon come from the game's Control NCA, which a mod folder can't replace, so the installer leaves them alone. An [optional tool](#optional-english-home-menu-title-and-icon) builds the English versions.

## FAQ

<details>
<summary><b>The game crashes after the opening cutscene or on the DQH2 loading screen.</b></summary>

A leftover `data/` folder from another download is mixed in. Extract the zip into an **empty** folder; `data/manifest.json` shows the version and edition. Ryujinx 1.1.x is recommended. Version 1.22 crashes in Ryujinx 1.1.x on the way to the DQH2 title (fixed in 1.23). Eden v0.2.1 can fail on the game's second movie even without the patch.
</details>

<details>
<summary><b>Where is <code>DQHeroes_EN_mod</code> created?</b></summary>

The installer creates it on your PC, by default next to `apply_patch.py`. For example, if the patch is in `C:\Games\DQH-Patch`, the mod is written to `C:\Games\DQH-Patch\DQHeroes_EN_mod`. To write it somewhere else, pass an output folder:

```sh
python apply_patch.py "D:\Dumps\DQH_romfs" "D:\Mods\DQHeroes_EN_mod"
```
</details>

<details>
<summary><b>Why isn't the finished mod available for download?</b></summary>

- **It contains the whole game data.** The mod holds full copies of the game's three `LINKDATA.BIN` archives, which are the publishers' content. Only the changes are distributed here.
- **It is too large.** The finished Undub files total about 7.2 GB, with single files up to 3.8 GB, and the Dub edition adds about 19 GB of movies. The patch data is about 670 MB (Undub) or 1.8 GB (Dub), split into 25 MB parts; since version 2.00 the installer downloads it from the assets repository.
- **It is built from your own copy.** The installer checks your dump first, so every player builds the mod from a game they own.

`.gitignore` excludes `DQHeroes_EN_mod/`, `atmosphere/` and `mods/`, so game files can't be committed by accident.
</details>

<details>
<summary><b>Why are some voices still Japanese in the Dub edition?</b></summary>

Those lines were recorded only for the Switch release, so no English recording exists. They are Ragnar's and Healie's lines, about 20 added battle calls, and the movie EV41, which keeps its English subtitles.
</details>

## Building from source

Players don't need this; the Undub or Dub zip is enough. This repository holds the source code without the patch data. To rebuild the patch data and `exefs/` from the game files, see [tools/README.md](tools/README.md) (pipeline) and [tools/dub/README.md](tools/dub/README.md) (Dub audio). [docs/TECHNICAL.md](docs/TECHNICAL.md) describes the formats and how the patch works.

<details>
<summary><b>Repository layout</b></summary>

```
apply_patch.py              installer (stdlib only); reads the edition and version from data/manifest.json
textlib.py                  v2.00: rebuilds the English text entries from the user's Japanese entries and the text tables
translation/text_tables_<edition>.json  v2.00: English strings of every changed text entry (release download)
downloads/                  v2.00: game data downloaded by the installer (created at install time)
apply_patch_switch.bat      drag-and-drop wrapper, Atmosphère layout
apply_patch_emulator.bat    drag-and-drop wrapper, emulator layout
mp4audio.py                 Dub release only: swaps the English audio into your own movie files at install time
data/manifest.json          Undub: list of the changed entries, with sizes, checksums and the files to download
data_dub/manifest.json      the same for Dub (the Dub release ships it as data/manifest.json)
                            (up to v1.26 these two folders also held the patch data itself; see the branch release-1.26)
exefs/                      IPS32 executable patch for update 1.0.3
translation/                Switch-only, previously unused and corrected lines (TSV/JSON, Switch control codes)
homemenu/                   optional English HOME menu title and icon builder (needs your own control.nacp and icon)
tools/                      build pipeline for the patch data and exefs/
tools/v2/                   makes the v2.00 release folders and the asset store from the v1.26 release
tools/dub/                  Dub-only tools: voice banks, battle-shout wave banks, movie audio
manifest.json, apply_patch_windows.bat (repository root)  left over from v1.16, not used any more
docs/                       TECHNICAL.md, STYLE_RULES.md, RAGNAR_BROGUE_STYLE.md, Dub remaining-Japanese list
```
</details>

## Credits

- **Official English text, graphics and font:** the PS4/PC releases by Square Enix / Koei Tecmo.
- **Switch-only and missing lines; patch tools; font and graphics rebuilds:** Claude (claude-opus-5-5), for the [dragonquestarchive](https://github.com/dragonquestarchive) project.
- **DSP-ADPCM encoder** used by the Dub tools: [gc-dspadpcm-encode](https://github.com/jackoalan/gc-dspadpcm-encode) by jackoalan (MIT).

## License

The code is licensed under [GPL-3.0](LICENSE); see [NOTICE.md](NOTICE.md) for what the license covers.

This is an unofficial fan project, not affiliated with Square Enix, Koei Tecmo or Nintendo. Please own the game you patch.
