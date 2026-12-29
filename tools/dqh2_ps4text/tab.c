#pragma GCC visibility push(hidden)
typedef unsigned char u8; typedef unsigned int u32;
/* one word per window: bits 12-31 (address - 0x800000)/4, bits 3-11 width/2, bits 0-2 lines; read by SKEY/SW/SL in port.c */
typedef u32 Site;
#define S(ra,w,l) ((((ra)-0x800000u)>>2)<<12|((w)>>1)<<3|(l))
/* return address on Switch, PS4 wrap width, PS4 line limit (0 = none); width 0 = it comes from the window */
const Site sites[]={
 S(0x8b6a90,0,2),     /* PS4 0x8b195a: box width - 96 */
 S(0x8eb384,800,0),   /* 0x8efb22 */
 S(0x8f115c,450,4),   /* 0x8f444a */
 S(0x8f62a4,660,0),   /* 0x8fabe3 (layout table 0x8fb170, entry 0x1d) */
 S(0x8f6ef4,660,0),   /* 0x8fb7ba (entry 0x0c) */
 S(0x8f2ec0,376,3),   /* 0x8f6efb: PS4 limit = lines at 376 px, at most 3 (0x8f6e0e-0x8f6e27); was 2 until build 37 */
 S(0x8f3cac,376,2),   /* 0x8f7e1b */
 S(0x930b88,300,3),   /* 0x944963 */
 S(0x97185c,490,4),   /* 0x994f87 */
 S(0x97a964,596,0),   /* 0x9a051d */
 S(0x982ddc,330,2),   /* 0x9a6087 */
 S(0x988244,644,0),   /* 0x9ad2c3 */
 S(0x98ec00,318,3),   /* 0x9b3bf5 */
 S(0x9a2b98,360,0),   /* 0x9c9d8a */
 S(0x9abba4,200,2),   /* 0x9d66ad */
 S(0x9f9fd8,600,0),   /* 0xa2af0a */
 S(0xa18470,336,0),   /* 0xa4d561 (0xa4a740, entry 0x2a) */
 S(0xa4efdc,360,0),   /* 0xa90749 (0xa8e630, entry 6) */
 S(0xac0f64,466,2),   /* 0xb21bc9 (box 576 - 2 x 55) */
 S(0xa110f8,450,0),   /* 0xa453e1 */
 S(0xa3bf68,510,0),   /* 0xa78ab0 */
 S(0xad23d4,330,3),   /* 0xb36721 */
 S(0xad4f48,294,3),   /* 0xb39543 */
 S(0x900cd0,600,2),   /* 0x908442 Control Method */
 S(0x935ef4,690,0),   /* 0x94a43b (second builder 0x8bb620) */
 S(0x96ca70,690,0),   /* 0x98cbca (second builder) */
 S(0x983c14,480,0),   /* 0x9a7157 (second builder) */
 S(0xac19b0,200,0),   /* 0xb225c0 (second builder), name in two rows */
 S(0xad6884,1022,3),  /* 0xb3a598 hero select description: width 468 x scale (port.c), 3 lines; 1022 = marker */
 0};
/* the typewriter: its capacity is the number of letters revealed so far */
const u32 noover[]={0x9aa440,0};
const Site msites[]={ S(0x8eb10c,800,0), S(0x8f2d64,376,3), S(0xa18320,336,0), S(0xac0ec4,466,2), 0 };
