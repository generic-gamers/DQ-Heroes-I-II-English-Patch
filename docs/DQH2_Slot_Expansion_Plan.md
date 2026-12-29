# DQH2 hero select / name entry: fixed glyph slots and the plan to restore the full PS4 English text

Status: analysis and plan only. Nothing in the patch or the repository has been changed.
Sources: Switch executable 1.0.3 (decompressed main, vaddr = file offset), PS4 `eboot.bin` (SELF; code segment readable, not encrypted), PS4 text CSV.
Addresses below are Switch main offsets unless marked PS4.

## 1. What a "slot" is

The slot is not a text-table field. Each text object is drawn by the glyph builder at `0x8af9dc`. Its arguments are: `x0` = text-window object, `x1` = start of a glyph-quad array, `x2` = string, `w3` = number of quads in that array (the glyph capacity), `w4` = flag. The loop walks `w3` quads at 0x48 bytes each, so any glyph beyond `w3` is dropped. Line breaks are skipped in the count. The arrays are fixed-size members of the screen object, and neighbouring arrays sit directly behind them.

## 2. The five shortened rows

| Row (Switch / PS4 entry 146) | Full PS4 English | Chars | Current patch text | Setup code | Capacity now | Array |
|---|---|---|---|---|---|---|
| 1028 / 1008 Lazarel description | A hot-headed young knight-in-training who'll stop at nothing to do what's right. | 80 | A hot-headed cadet who does what's right. | fn around `0xad67c0`; `mov w3,#0x2a` at `0xad6868`; rows loaded at `0xad6820/28` | 42 | `this+0x120`, 42 x 0x48 = 0xBD0, ends at `0xCF0` |
| 1029 / 1009 Teresa description | A cool, collected young knight-in-training who leads with natural wit and talent. | 81 | A cool-headed cadet who leads with wit. | same function | 42 | same array |
| 1030 / 1010 Name prompt (hero) | Please choose a name for your hero. | 35 | Name your hero. | text copied at `0xaa0560` into a 61-byte buffer (`this+0x2323`, `mov w1,#0x3d` at `0xaa0574`); drawn at `0xaa78c0` with `mov w3,#0x14` at `0xaa7948` | 20 | `this+0x1d28`, 20 x 0x48 = 0x5A0, ends at `0x22C8`; the next field is the string buffer at `0x2310` (one spare quad only) |
| 1031 / 1011 Name prompt (cousin) | Enter a name for your hero's cousin. | 36 | Name your cousin. | same draw as above (row chosen by flag at `0xaa0560/68`) | 20 | same array |
| 1522-1524 / 1502-1504 Button guide | `[X] Reset`, `[R] Rotate`, `[L][R] Zoom Out/In` | 7, 8, 14 glyphs (icons count 1, space counts 1) | `[X]Undo`, `[R]Spin`, `[L][R]+/-` | fn `0xaa0030`, called from `0xa9a398`; `mov w3,#5` at `0xaa01b0`, `0xaa02f4`, `0xaa0338` | 5 each | three separate 5-quad arrays (first at `x20+0x6e98`), one per label |

Needed capacities to hold the full text: description 81 (Teresa is the longest), prompt 36, button labels 7 / 8 / 14. All six are well inside what the strings themselves allow, so only the arrays and the box geometry need to change.

The 61-byte prompt buffer already holds 36 characters, so the text buffer is not a limit (the PS4 buffer is 361 bytes, but 36 fits in 61). The prompt's line-count clamp at `0xaa05c0` is 5 lines, which is also enough.

## 3. How the PS4 release got around it

From the PS4 `eboot.bin` (ELF code segment at SELF offset `0x8390`, vaddr 0):

- Hero description (rows 1008/1009): code at `0x73a524/0x73a52b` loads the row, then calls the glyph builder with `ecx = 0x17a` = 378 glyphs, array `this+0x120`, same start offset as the Switch. The PS4 simply allocated a much larger array (378 vs 42). Result: both descriptions fit with plenty of spare room.
- Name prompts (rows 1010/1011): code at `0x6ec81e` and `0x6eca1e` formats the row into a buffer with size `esi = 0x169` (361 bytes), where the Switch uses 61. Both PS4 and Switch use the same function shape; PS4 just has larger buffers.
- Button guide (rows 1502-1504): code at `0x6ec3fb..0x6ec415` fetches the three labels and joins them with one format string into a single 128-byte buffer (`esi = 0x80`), then draws the whole line with glyph capacity `0x87` = 135. The Switch instead draws each label on its own with capacity 5.

So the PS4 answer is "bigger arrays" (and, for the button guide, one combined text line with one large array). The Japanese Switch layout was sized for the short Japanese strings, and the Switch executable was never given the larger arrays.

## 4. Plan

Principle: copy the PS4 approach (larger arrays, same glyph builder), patch the Switch executable through the existing code-cave mechanism (`tools/exepatch.py`, caves in the zero padding after the PLT, tested with unicorn as done for the word-wrap and name-length patches). No text-table changes other than restoring the PS4 rows.

**Step 0. Confirm sizes before writing anything**
1. Find the screen-object allocation size and the constructors for the hero-select object (the object that owns `this+0x120` and `this+0x1d28`), and every function that reads or writes `this+0xCF0 ... 0x2310`. This decides in-place vs relocation. Current evidence: the description array ends at `0xCF0` and the prompt array at `0x22C8`, with only one spare quad behind the prompt array, so in-place growth is not possible.
2. Check for free space that survives the object lifetime: either (a) enlarge the object's `operator new` size argument and append new arrays at the end, or (b) place the arrays in NSO `.bss` by raising the bss size in the NSO header and pointing the builder at fixed addresses. Prefer (a) if the object is heap-allocated by a single `new` call with a constant size (one immediate to change); fall back to (b) if it is static.
3. Dump the layout args of the description box (position/size vector passed to `0x8af8b0` with `w4=0xf`, and the box height constants near `0xad67c4`) and the prompt box (`0xaa78cc` sets a 32.0 x 32.0 size pair), plus the three button-label boxes, to know the width each can hold.

**Step 1. Description boxes (rows 1028/1029)**
- Allocate an 81-quad array (81 x 0x48 = 0x1488, i.e. +39 quads over the current 0xBD0), preferably 96 for margin, then change `add x1, x19, #0x120` at `~0xad6864` to the new array and `mov w3,#0x2a` at `0xad6868` to 81/96. The same string pointer and `w4=0` stay unchanged.
- Rebuild the 2-line break: the full text (80/81 chars) needs about 4 lines at the current ~21 glyphs per line, so either widen the box, increase its height, or let the word-wrap patch (v1.10) wrap it (the line-break rule counts glyphs without the break). The box geometry values from Step 0.3 decide whether this is a data edit (constants) or needs a code edit.
- Check the overlap with the hero portrait/arrow UI at 1080p and 720p.

**Step 2. Name prompts (rows 1030/1031)**
- New array of 36-40 quads (0xA20-0xB40 bytes) and update `mov w1,#0x3d` only if a longer text is ever used (not needed for 35/36 chars).
- Change `add x1, x19, #0x1d28` at `0xaa7a80` (where `w8=0x1d28`) and `mov w3,#0x14` at `0xaa7948`.
- Also check the second glyph array path at `0xaa7a8c...` which uses arrays at `+0x270`, `+0xae0`, `+0x12c0`, `+0x19c8` (the keyboard rows) so they are not disturbed.
- Check the box width constants (the 32.0 pair at `0xaa78cc` and the 0x44f00000 = 1920 width at `0xaa79c8`) so the 36-glyph text fits at the current font size, or let word-wrap place it on two lines.

**Step 3. Button guide**
- Two options: (a) keep three labels and raise each capacity to 8 / 9 / 15 by relocating each array (each array also sits among others, so the same relocation approach applies); or (b) copy the PS4 approach: build one combined string and draw it in one array of 32 quads (PS4 uses 135 for a 128-byte buffer; the PS4 text is about 40 glyphs). Option (a) is lower risk because it keeps the Switch's three-button layout and button positions; option (b) needs a layout redesign. Recommended: (a).
- Check label box positions so "Zoom Out/In" (14 glyphs with two icons) does not run into the neighbouring label; reposition the three labels if needed (position vectors are set just before each builder call, e.g. `0xaa0324..0xaa0348`).
- Restore the PS4 strings `\eP2 Reset`, `\ePK Rotate`, `\ePB\ePC Zoom Out/In`, which are already supported by the control-code conversion; confirm the space after the icon does not exceed the capacity count.

**Step 4. Text rows**
- Remove the six overrides (`TT-19755/56/57/58`, `TT-20194/95/96` in `translation/overrides.tsv`), letting the PS4 rows flow through `assemble_text.py`. Update the fit tables (`fit_v116.json`) so the width check uses the new widths for these rows.

**Step 5. Verification**
1. Unicorn tests as for earlier patches (`emu_tests/`): run the real glyph builder at `0x8af9dc` with the new arrays and the full strings; assert glyph count == string length, no writes outside the new arrays, and that neighbouring fields are untouched (compare the object memory before and after).
2. Re-run `tools/verify.py` / `verify_text.py` (they must still show 0 placeholder mismatches); add a check that the patch sites decode to the expected instructions in the unpatched 1.0.3 executable.
3. In-game (Undub and Dub): hero select with both heroes, press the rotate/zoom/reset controls to confirm the button guide, name entry for hero and cousin, and the screens that follow. Also test at both docked and handheld resolutions.
4. Regression: 7-letter name entry still works; other screens using the same object are unchanged.

**Step 6. Release housekeeping (when approved)**
- Update `README.md` (remove the five rows from the Short slots list), `CHANGELOG.md`, `docs/TECHNICAL.md`, `tools/README.md`, version number, and the project notes. Rebuild both editions.

## 5. Risks and unknowns

- Object layout and allocation size are not yet confirmed (Step 0); this decides how large the change is.
- The box geometry may be a fixed texture/frame (the description frame is a graphic). If the frame is too small for four lines the text must be smaller, or the frame graphic enlarged.
- The `x1` argument in several callers is computed from other offsets; each use of the relocated array must be updated (descriptions: one caller found; name prompt: one caller found at `0xaa7a80`; more may exist, for example the cursor/selection code).
- None of this has been tested in-game; the plan needs a test on real hardware or an emulator before release.

## 6. Step 0 results (added after starting work; read-only, nothing patched yet)

Object and layout (Switch 1.0.3 main):
- Everything lives in one hero-select screen object, allocated at `0xa9ba24` with size `0x51b98` (`mov w1,#0x50000` at `0xa9ba04`, `movk w1,#0x1b98` at `0xa9ba10`). Growing it is a two-instruction change, and the heap has no other constraint found.
- Description panels: two panels at `this+0x48` with stride `0xcf0` (`0xa9f288`); the 42-quad array is the last member of each panel, so it cannot grow in place. One caller (`0xa9f2b4`). The flag `w24` (= `w3` on entry) is 1 for panel 0 (Lazarel) and 0 for panel 1 (Teresa). Panel ctor loop: `cmp x23,#0xbd0` at `0xa9d1c8`.
- Name prompt: sub-object at `this+0x24b8` (caller `0xa9a284`) and a second instance at `this+0x3b260` (caller `0xa756d4`), both drawn by the same function (`0xaa78a4`), so there are two copies of the 20-quad array to relocate. The existing v1.06 patch already placed the 7-quad name array directly before the heading array (obj+0x1b30 + 7 quads = 0x1d28). Ctor loop for the heading quads: `cmp x22,#0x5a0` at `0xaa6f2c`.
- Button guide: three contiguous 5-quad arrays at `this+0x26e98 / 0x27000 / 0x27168` (ends `0x272d0`), set up in `0xaa0030`, which also registers the range `[this+0x26e30, +0x4a0)` in a draw list (`0xaa0478..0xaa04b0`).
- Description box is 276 x 158 units, which holds roughly 4-5 lines at the current size, so the full 80/81-character texts should fit once the array is large enough.

Two things make this bigger than a capacity change:
1. The ctor initialises every quad of every array (font pointer, colour bytes, flags) in loops, so each relocated array needs the same initialisation (a template copy from an initialised quad is enough, since all quads are initialised identically).
2. The renderer finds quads through draw-list entries (begin/end pointers), not through the builder; the builder (`0x8af9dc`) never stores its array pointer. Each relocated array therefore needs its draw-list registration updated as well as the builder call.

Revised work list: alloc size (1 site); template-copy init cave after the ctor (`0xa9ba38`); builder call redirects (desc `0xad6864/68`, prompt `0xaa7a80/0xaa7948`, buttons `0xaa01e8/0xaa01b0`, `0xaa02f4`, `0xaa0338`, `0xaa0440`); draw-list registration for each array (sites still to be located); the second prompt instance; and keeping the old arrays untouched so nothing else reading them breaks.

Honest risk: this is a renderer-level change with no way to run the game in this environment. It needs a real in-game test (Eden) after each stage, so the recommended order is descriptions first, then prompts, then buttons.
