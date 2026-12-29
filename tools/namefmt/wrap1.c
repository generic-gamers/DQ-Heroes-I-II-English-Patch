// PS4 widths of DQH1 text (PS4 eboot, text builder 0x197d50). Linked at 0x14d3d8, the old body of DQH1's print function 0x14d3d0, which now jumps to print1. address = the call on the Switch + 4 (return address).
// Windows in which the PS4 wraps the text itself (wrap flag): first the build calls, then the measuring calls of the same texts. 0 = speech window (width by its box),
// 1 = help bar (whole letters of its box - 2, + 24).
#define S(ra, w) ((ra##u >> 2) << 11 | (w))
// P: windows whose letters are 28 px on the PS4 and 32 px on the Switch (found 28 Dec 2026, sizes read from both programs: tools/ps4cmp/audit_1228/szall.py).
// Bit 31 = draw at 28 px (namefmt.c). Only in the build with letters at 100% of the PS4 size (mk.sh sets PS28); at 80% the letters stay as they are.
#ifndef PS28
#define PS28 0
#endif
#define P(ra, w) (S(ra, w) | (unsigned)PS28 << 31)
__attribute__((section(".wtab"), visibility("hidden"))) const unsigned sites[] = {
    S(0x16e34c, 480),
    S(0x171090, 736),
    P(0x178bc8, 385),
    P(0x17e02c, 321),
    P(0x183928, 321),
    P(0x1886d4, 321),
    S(0x18d07c, 480),
    S(0x18db64, 480),
    P(0x196484, 385),
    P(0x196644, 416),
    S(0x197028, 736),
    S(0x1a2c60, 644),
    S(0x1ac4e4, 0),
    P(0x1b1680, 321),
    P(0x1bb864, 321),
    P(0x1bdf94, 320),
    S(0x1c6c98, 640),
    P(0x1e6cf4, 321),
    S(0x1f77e8, 640),
    P(0x1fbaa4, 321),
    S(0x205e0c, 736),
    S(0x20bf44, 480),
    S(0x255d7c, 736),
    S(0x282f40, 736),
    S(0x283518, 592),
    S(0x283698, 736),
    S(0x296dec, 513),
    S(0x2ab274, 392),          // hero select description (PS4 0x2be220: letter size x 14, spacing 8). 0x2ac93c reaches the builder with a tail jump (0x2acd30 b),
                               // so the return address is that of its only caller 0x2ab270 (was keyed 0x2acd34, which never matched: one line in v1.24)
    S(0x16e228, 480),
    S(0x196e0c, 736),
    S(0x1a2834, 644),
    S(0x1ac518, 0),
    S(0x1f7774, 640),
    S(0x20bdf8, 480),
    S(0x255d0c, 736),
    S(0x282e38, 736),
    S(0x283194, 736),
    S(0x283214, 592),
    S(0x296d2c, 513),
    S(0x229724, 280),
    S(0x229670, 280),
    S(0x1aafa8, 1632),
    S(0x1aaee4, 1632),
    S(0x2179d0, 1632),
    S(0x217908, 1632),
    S(0x1a7e2c, 960),
    S(0x1a7d40, 960),
    S(0x15fc84, 1),
    S(0x1bbbb0, 321),          // PS4 0x1b47ca sort label: with the wrap flag set the PS4 builder ignores the width limit it is given (0x197fd9), so it wraps
    S(0x1bbcd8, 321),          // PS4 0x1b48c2 the same (both were in maxw[] as limits 234 and list edge - 192 until build 37)
    0 };
// 28 Dec 2026 (after v1.24): further calls on the same window state after the PS4 has set the wrap flag (the builder never clears it), paired by the order
// of the builder calls in the same function. All are short labels and button prompts; the PS4 wraps them at the window's width. Kept in .rodata (inside
// the code area) because the room of .wtab (0x14d3d8-0x14d5c0) is full.
__attribute__((visibility("hidden"))) const unsigned sites2[] = {
    S(0x17e1cc, 321),          // PS4 0x17a814 (item window, "View Details")
    S(0x188760, 321),          // PS4 0x17fac8 (recipe window, "Dropped By")
    P(0x1966a0, 416),          // PS4 0x1893e0
    S(0x1967e4, 416),          // PS4 0x1894ea ("---")
    S(0x1b1780, 321),          // PS4 0x1aefef ("View Details")
    S(0x1bb95c, 321),          // PS4 0x1b46ac ("View Details")
    S(0x296fd8, 513),          // PS4 0x2830e4 (trophy window, "Accolades")
    0 };
// One-line labels: the PS4 passes a width limit (longer text is squeezed to it), the Switch passes 0 = no limit.
// 1024 + k: right edge of the list window (object + 0x18c, + 0x194) - k, as on the PS4 (object + 0x17c, + 0x184).
__attribute__((section(".wtab"), visibility("hidden"))) const unsigned maxw[] = {
    S(0x15b040, 180),
    S(0x15b170, 180),
    S(0x15b874, 224),
    S(0x16836c, 320),
    S(0x16cda4, 384),
    S(0x1701b4, 224),
    S(0x172114, 230),
    S(0x172198, 390),
    S(0x177048, 384),
    S(0x178374, 170),
    S(0x1818c4, 416),
    S(0x18351c, 160),
    S(0x183648, 160),
    S(0x183804, 160),
    S(0x183890, 160),
    S(0x185d50, 384),
    S(0x18ddd8, 320),
    S(0x18f0c0, 196),
    S(0x18f4e8, 320),
    S(0x191a60, 196),
    S(0x191af4, 192),
    S(0x191cac, 192),
    S(0x191d34, 192),
    S(0x192240, 320),
    S(0x1961ec, 448),
    S(0x198410, 96),
    S(0x199068, 96),
    S(0x19c27c, 196),
    S(0x19c2a0, 192),
    S(0x19c2c4, 192),
    S(0x19dfb4, 384),
    S(0x19eaec, 640),
    S(0x19f21c, 320),
    S(0x19f2c0, 320),
    S(0x1a21cc, 372),
    S(0x1a3ce4, 384),
    S(0x1a4d24, 448),
    S(0x1b20b8, 174),
    S(0x1c179c, 210),
    S(0x1c1830, 210),
    S(0x1c18c0, 125),
    S(0x1c1ec4, 320),
    S(0x1c1f94, 320),
    S(0x1c2408, 174),
    S(0x1c77cc, 364),
    S(0x1d3df4, 140),
    S(0x1dad8c, 194),
    S(0x1dd6d8, 188),
    S(0x1e85f4, 192),
    S(0x1e8910, 138),
    S(0x1eb08c, 192),
    S(0x1f20cc, 298),
    S(0x1fb5d0, 482),
    S(0x286930, 168),
    S(0x28a0a4, 300),
    S(0x290bb8, 256),
    S(0x29184c, 384),
    S(0x291e98, 256),
    S(0x2b18cc, 140),
    S(0x2b19fc, 140),
    S(0x178490, 1024 + 224),
    S(0x1c2524, 1024 + 228),
    S(0x1daf50, 1024 + 192),
    S(0x1e8a4c, 1024 + 192),
    // Found 28 Dec 2026: the PS4 box sizes are set once by the window constructors, and the Switch windows have the same positions and sizes (checked in both
    // programs). Where the Switch places the text at another offset in the box, the limit keeps the PS4 right edge (PS4 limit + PS4 offset - Switch offset).
    S(0x1b21e8, 812),          // PS4 0x1af713: box width 1040 (0x1ae5ec) - 228
    S(0x1eb7b0, 248),          // PS4 0x1d701f: box width 656 (0x1d6277) - 408
    S(0x1eeafc, 358),          // PS4 0x1db8fd: box width 428 (0x1db110) * 0.5 = 214 at offset 400; Switch offset 256
    S(0x1f21a8, 668),          // PS4 0x1de168: box width 1020 (0x1de37b) - 352
    S(0x1dd95c, 1024 + 192),   // PS4 0x1cd471: window left + window width - 242 (PS4 offset); Switch offset 192 (window from x25 - 0xb6e8)
    S(0x1fb860, 2000),         // PS4 0x1e57f8: right edge 554 (modes 3, 4) or box width 664, minus the text offset of the mode (namefmt.c)
    // PS4 0x17afb0 (Switch 0x1803ec) passes the measured width of the same text at the same size: no limit in effect, nothing to add.
    0 };
