# DQ Heroes I·II English patch v1.16: textbox and DLC audit

## DLC in the patch
- The unlock code (first-print bundle: Dragon Quest II hero costumes, 3 bonus balls, 1 quicksilver key) is in `exefs/5C598E5025BF97BCEC69E67213B48503.ips`, which is in part 1 of the release.
- All DLC-related text is in English in the build:
  - costume names "Dragon Quest II" (Lazarel and Teresa);
  - the Quester's Rest claim messages (36/397–406);
  - "Claim Rewards" and the online-bonus messages;
  - the 15 bonus weapons and the builder's mallet (DQH2 weapon rows 127 and 250–262), with names and descriptions in the PS4 wording.
- Fixed: message 36/1377, shown when a DLC costume arrives, had the character and costume swapped. It now reads "Received a costume for %s: %s." (character first, costume second).

## Textbox wrapping
I measured all 30,843 built strings against their boxes, using the patched font widths. Placeholders were counted at full name width.

| Check | Before (v1.15) | v1.16 |
|---|---|---|
| Text with more lines than its box shows | 605 | 0 |
| Lines wider than their box | 0 | 0 |
| Subtitle lines too wide or over 2 lines | 0 | 0 |
| Executable strings that don't fit | 0 | 0 |

How the 605 were cleared:
- **255 lines reworded to fit**, keeping their meaning and tone.
  - 194 are DQH1 dialogue, which shows 3 lines; the official English needed 4.
  - The rest are help text, descriptions and tips.
  - Full before/after list: `DQH_v1.16_fit_changes.csv`.
- **Legal notices.** The first row of each notice held the entire notice, on top of the rows below it. Each row now holds only its own line.
- **Letter sign-offs** are one line.
- **DQH1 ally defeat cries** are wrapped into their two-line balloon.
- **DQH2 one-line texts** are left to the game's own word wrap or shrink-to-fit instead of hand breaks.
- **Box heights** in single-type windows (dialogue, objectives, letters, skill descriptions) are taken from the longest Japanese text in that window.

## Left as is
- **45 short labels** are wider than the widest Japanese label in their column:
  - DQH2 multiplayer recruiting slogans and a few DQH2 names. DQH2 shrinks these to fit.
  - 7 DQH1 monster-ally nicknames (the official PS4 names, such as "Choptimus Prime").
- **One-line DQH2 texts the game wraps or shrinks (62):** nothing is cut off, but text in a window that shrinks may look narrower.
- **Untested in-game:** these limits come from the Japanese layout, so in-game checks are still worth doing on:
  - DQH1 dialogue;
  - the letter screen;
  - the legal notice screens.
