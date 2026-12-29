# Manual pages with Switch buttons (29 Dec 2026)
Turns the PS4 English manual pages (DQH1 5621-5663, DQH2 8838-8907) and two DQH2 tutorial pictures (8785 sub 134, 147) into Switch versions.
Work folder in the scripts: /tmp/m (en/ = English pages, jp/ = Japanese Switch pages, out/ = result).
1. `x1.py`, `x2.py` Japanese pages from the RomFS parts; `sheet.py` English pages.
2. `det.py`, `cls2.py`-`cls4.py`, `scan.py`, `tabs.py` find the button symbols and labels.
3. `harv.py`, `eng.py` take the letters of the pages; `plate.py` makes the clean parchment.
4. `main1.py` icons and re-spaced lines, `main2.py` paragraphs with new words, `shots.py` prompts inside the screenshots.
Result: outputs/Switch_English_Graphics/Manual_Switch_Buttons. `../gfx_update.py` puts it into a build.
Mapping: square Y, triangle X, circle A, cross B (cross = "use" is A: 5631, 5654, 5658, 5661, 8894, 8902), L1 L, R1 R, L2 ZL, R2 ZR, R3 Right Stick Button, touch pad -, OPTIONS +.
