# Licensing notice

## Covered by the GNU General Public License v3.0

The **source code** in this repository is released under the GNU General Public License, version 3 or (at your option) any later version. The full text is in [LICENSE](LICENSE). The code is:

- `apply_patch.py`, `textlib.py`, `apply_patch_switch.bat`, `apply_patch_emulator.bat`
- everything under `tools/`, including `tools/lib/`

Each Python file carries an `SPDX-License-Identifier: GPL-3.0-or-later` header.

## Not covered by the GPL

The game, its text, graphics, fonts and executable are the property of their copyright holders: SQUARE ENIX CO., LTD. and KOEI TECMO GAMES CO., LTD. That includes the official English text, graphics and font of the PS4/PC releases. This project cannot place that material under any licence.

Parts of these files are derived from that material:

- `data/` and `data_dub/` of versions 1.x (the appended archive entries contain English text, textures, font glyphs, voices and movie data taken from or adapted from the official releases); since version 2.00 these folders hold only lists and checksums
- `translation/text_tables_Undub.json` and `translation/text_tables_Dub.json` (version 2.00: the English text)
- the files in the separate [assets repository](https://github.com/generic-gamers/dq-heroes-i-ii-english-patch-assets) (version 2.00: graphics, font, voices and movie data)
- `exefs/` (a binary patch of the game executable)
- the lines in `translation/overrides.tsv` that correct official English text

They are distributed only to let owners of the game patch their own copy. They are not part of the GPL-licensed program and no licence to the underlying game content is granted.

Lines translated new for this project are marked "Translated by Claude (claude-opus-5-5)" in the translation table. They appear in `translation/unused_en.tsv` and in the `*`-marked rows of `translation/overrides.tsv`.

DRAGON QUEST is a registered trademark of SQUARE ENIX HOLDINGS CO., LTD. Nintendo Switch is a trademark of Nintendo. This project is not affiliated with or endorsed by them.
