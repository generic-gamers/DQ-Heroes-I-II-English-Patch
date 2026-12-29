"""DQH2 word-wrap patch. DQH2's glyph builder (0x8af9dc) wraps only in windows that set the wrap flag [obj+0x27e8c]
(otherwise it shrinks the text to fit), and it breaks per character. Here, at a space in a wrapping window, the builder
adds up the following ASCII word and, if the word would not fit on the line, turns the space into a line break.
Windows that do not set the flag, long words and non-ASCII text are untouched. Cave: zero padding after the PLT."""
import keystone
ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN)
CAVE=0xdc2680
HOOK=0x8b0084; CONT=0x8b008c; SKIP=0x8b0190
def asm(src,addr):
    enc,n=ks.asm(src,addr); return bytes(enc)
SRC=f'''
    ldrb w9,[x22]
    cbz w9,skip
    cmp w28,#0x20
    b.ne cont
    sub sp,sp,#0x50
    stp x10,x11,[sp]
    stp x12,x13,[sp,#0x10]
    stp d16,d17,[sp,#0x20]
    stp d18,d19,[sp,#0x30]
    str x8,[sp,#0x40]
    ldur x10,[x29,#-0xb0]
    ldr s16,[x10]
    ldr s17,[x26]
    mov w11,#0x20000
    movk w11,#0x7e4c
    ldr s18,[x19,x11]
    fadd s18,s18,s16
    fcmp s17,s18
    b.le fits
    fmov s18,w24
    fmul s18,s18,s16
    fadd s17,s17,s18
    adrp x13,#0x1837000
    ldr x13,[x13,#0x8a8]
    mov x10,x21
    mov w8,#0
wloop:
    ldrb w11,[x10],#1
    sub w12,w11,#0x21
    cmp w12,#0x5d
    b.hi wend
    add w12,w12,#1
    ldr s18,[x13,w12,uxtw #2]
    fmul s18,s18,s16
    fadd s17,s17,s18
    add w8,w8,#1
    b wloop
wend:
    cbz w8,fits
    fcmp s17,s8
    b.lt fits
    ldp x10,x11,[sp]
    ldp x12,x13,[sp,#0x10]
    ldp d16,d17,[sp,#0x20]
    ldp d18,d19,[sp,#0x30]
    ldr x8,[sp,#0x40]
    add sp,sp,#0x50
    mov w28,#0xa
    b skip
fits:
    ldp x10,x11,[sp]
    ldp x12,x13,[sp,#0x10]
    ldp d16,d17,[sp,#0x20]
    ldp d18,d19,[sp,#0x30]
    ldr x8,[sp,#0x40]
    add sp,sp,#0x50
cont:
    b {CONT:#x}
skip:
    b {SKIP:#x}
'''
def build(cave=CAVE):
    return asm(SRC,cave),cave
if __name__=='__main__':
    b,c=build(); print(len(b),hex(c))
