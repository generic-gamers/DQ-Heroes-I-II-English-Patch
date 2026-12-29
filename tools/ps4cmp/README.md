# PS4 text comparison
Work copies of the scripts that compare the patch text with the PS4 files. They were run from one folder under their names without the `text_` prefix.
Order: text_final / text_full / text_full2 (load texts) -> text_sub, text_align, text_plan, text_gen, text_verify (cutscene subtitles) -> text_alignall (all other tables) -> text_build_pin (writes translation/ps4_exact_v123.json) -> text_check, text_trial_assembly (checks) -> text_change_list (docs/PS4_Text_Changes_v1.23.xlsx).
text_final empties PS4EXACT on purpose: the baseline must be the text before the pin, otherwise text_build_pin writes an incomplete file.

Cutscene subtitle times: sub_load, sub_swtab, sub_subtab (read the tables) -> sub_extras, sub_look, sub_win, sub_timechk (find the 36 PS4 lines without a Switch row and their times) -> sub_mkevents (writes translation/ps4_subtitle_events_v123.json) -> sub_sim (replays both programs' subtitle logic) -> sub_xl, sub_fin (spreadsheet). They were run without the sub_ prefix (sub_load as subload.py, sub_swtab as swtab.py, sub_subtab as subtab.py). sub_forms counts names, articles and plurals. code_*: disassembly helpers.

Dub subtitles: sub_mkdub (writes translation/ps4_subtitle_times_en_v123.json) -> sub_dubsim (plays the PS4 table and the Dub table through the game's logic). Name forms: sub_mkforms (PS4 forms and grammar flags; DQH2 entry 6075, DQH1 entry 6229) -> sub_enc, sub_mkmsgs (message list) -> ../namefmt/test_namefmt.py with sub_pf (program in a CPU emulator), sub_final_exe. sub_ps4rel, sub_jt: relocation and jump tables of the PS4 program.

d2five.py, d2same.py: DQH2 windows added to the wrap table in program build 31 (needs internal_30.ips and the current port build).

d2fit.py, d2nobreak.py, test_inst27.py: checks for test_27a (width limits, removed line breaks, installer). sites34.py, setter.py, setchk.py, pairs.py, gap2.py, neq.py: pairing of PS4 and Switch width limits.

## Internal program build 36 (28 Dec 2026)
- `kbmove.py`: cursor movement of the name entry against the PS4 program itself (x86 code of the PS4 eboot in a CPU emulator), every key, button, press and hold.
- `kbwin.py`: whole name entry windows of both games: keys, places, typing, deleting, OK, ten letters, foreign writes. `kbpic.py` draws them with the new font textures.
- `d1acc.py`, `d2acc.py`: accented letters, curly quotes and typed names (12 letters) through the builder and measuring routines. `d1lim.py`: PS4 widths of `namefmt/wrap1.c`. `d1cry.py`: battle cries and subtitles of DQH1, old and new text.
- `name_box.py` belongs to build 35 (seven letters, old memory places); `kbwin.py` takes its place.
- `../dqh2_ps4text/codecheck.py [file.ips]`: is the space the patch uses for its own code really unreachable in the original program? Found the error of builds 34 and 35 (0x462764).
