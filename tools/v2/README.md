# v2.00 build tools (release without game data)

- `make_v2.py V126_PATCH_DIR ROMFS OUT_RELEASE_DIR OUT_ASSET_DIR`: makes the v2.00 release folders (installer, program patch, English text tables, manifest) and the asset store for the public assets repository from the v1.26 release folders and the Japanese RomFS. Needs `textlib.py` (here) and `tools/lib/ld.py` on the Python path.
- `textlib.py`: text tables (`make_entry`) and the rebuild the installer uses (`apply_entry`).
- `apply_patch.py`: the v2.00 installer, copied into both release folders by `make_v2.py`.

Asset repository: generic-gamers/dq-heroes-i-ii-english-patch-assets, tag per version. Set `DQH_ASSETS_REPO` / `DQH_ASSETS_URL` to build for another location.
