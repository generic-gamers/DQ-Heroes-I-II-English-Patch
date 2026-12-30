# Dub edition tools

The Dub edition is the Undub patch (same text, graphics and executable patch, same version number) plus the PS4
English voices:

| Step | Script | What it does |
|---|---|---|
| 1 | `dub_extract.py` | run where the game files are: copies the audio tracks of the PS4 and Switch story movies into small `.aud` files, with the Switch MP4 headers and checksums |
| 2 | `dub_movies.py` | lines up the PS4 English movie audio with each Switch movie and encodes it to AAC frames that fit the Switch file (`movie_audio.py`) |
| 3 | `dub_voice.py` | rebuilds the two in-game voice banks with the English clips (`voicebank.py`, `ktss.py`, DSP-ADPCM encoder `dspenc.c` + `grok.c`) |
| 3b | `dub_wavebanks.py GAME MAP PS4_DIR [SWITCH_DIR]` | rebuilds the battle-shout / short-line wave banks (KWBN) with the PS4 English tones (`wavebank.py`); `dub_extract_banks.py` collects the PS4 banks on the PC |
| 4 | `DQH_VARIANT=Dub assemble_patch.py` | writes `data_dub/`: the Undub entries plus the voice banks, the wave banks and `data_dub/dub/**.dqha` (movie audio) |
| 5 | `DQH_VARIANT=Dub package_release.py OUT` | release zip `DQH_English_Dub.zip` (with `--parts`: `DQH_English_Dub_v<version>_partN.zip`); v1.x only, v2.00 uses `tools/v2/make_v2.py` |

`mp4audio.py` swaps the audio frames into the user's own Switch movies at install time without touching the video or
the container layout. `grok.c` is jackoalan's DSP-ADPCM encoder (MIT licence, https://github.com/jackoalan/gc-dspadpcm-encode).
