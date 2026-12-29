.section .r2,"ax"
.global glyph
glyph:                       // DQH2 0x90726c: x0 = text state, w1 = packed code -> w0 = glyph index; the advance (float bits, 36 px letters) is left in gw
    stp x0,x1,[sp,#-0x20]!
    str x30,[sp,#0x10]
    mov w0,w1
    bl xkey
    adrp x8,gw
    tbnz w0,#31,1f
    adrp x9,XW
    add x9,x9,:lo12:XW
    ldrb w9,[x9,w0,uxtw]
#ifndef KBF_LO
#define KBF_LO 0x6666
#define KBF_HI 0x3f66
#endif
    movz w10,#KBF_LO
    movk w10,#KBF_HI,lsl #16 // 36/32 x letter scale (tools/fontpatch.py DQH_FSCALE; 0.9 for 0.8, mk.sh sets it)
    fmov s1,w10
    ucvtf s0,w9
    fmul s0,s0,s1
    str s0,[x8,:lo12:gw]
    ldr x30,[sp,#0x10]
    ldr x8,[sp],#0x20
    movz w9,#0x7e40
    movk w9,#2,lsl #16
    strb wzr,[x8,x9]
    add w0,w0,#0xe91         // row 33 of the font, 113 cells per row
    ret
1:  movz w9,#0x4210,lsl #16
    str w9,[x8,:lo12:gw]
    ldr x30,[sp,#0x10]
    ldp x0,x1,[sp],#0x20
    movz w9,#2,lsl #16
    b glyph_next
.global getgw
getgw:                       // advance of the letter just looked up -> w8 and w9
    adrp x9,gw
    ldr w9,[x9,:lo12:gw]
    ret
.global getgw8
getgw8:
    adrp x8,gw
    ldr w8,[x8,:lo12:gw]
    ret
