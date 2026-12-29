# Interface labels and sheets (29 Dec 2026)
- `make.py SOURCE OUTPUT`: labels that are Japanese in the PS4 English release too: Healstones, Random, the tutorial template, the counting mark. Output: Switch_English_Graphics/Battle_Labels.
- `sheets.py CURRENT ORIGINAL PS4 OUTPUT`: sheets rebuilt with the official PS4 English art, and Attack 4. Output: Switch_English_Graphics/Interface_Sheets.
- `lettering.py`: letters drawn at 8x. Fonts: Inter (OFL), TeX Gyre Termes (GUST licence; only the 4 of Attack 4).
- Pictures of uncompressed textures keep the byte order of the file (blue first); compressed ones are normal RGB.
- Compression: tools/bcbest.py (needs quicktex). Unchanged blocks keep the data of the game.
