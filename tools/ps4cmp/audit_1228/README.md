# Check of 28 Dec 2026 (after v1.24): windows still different from the PS4
- First, in /tmp/w, run the sweep that writes d1ps4_ins.pkl, d1ps4_calls.pkl and d1ps4_wrapfn.pkl (inline in the session; it lists every call of the PS4 DQH1 builder 0x197d50 and every store of wrap flag 1 at state+0x48).
- d1wrapw.py: the PS4 width (state+0x28) and line spacing (+0x24) at each wrap-flag store.
- d1match.py: float constants before every Switch DQH1 builder call (0x158db4 / 0x14d3d0) and before every PS4 wrapping call, with the best matches.
- d1fn.py: builder calls per function on both sides, for pairing by order.
- dqh2_limits_gap.txt: output of /tmp/w/gap.py (DQH2 PS4 width limits outside tab.c).
Results: claude/DQHeroes/STILL_DIFFERENT_FROM_PS4_CHECK_2026-12-28.md in the project.
