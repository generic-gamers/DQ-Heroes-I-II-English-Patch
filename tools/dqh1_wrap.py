"""DQH1 word-wrap patch: ASCII words are no longer split mid-word; lines break at a space when the next word does not fit.
Cave code lives in the zero padding after the PLT (0xdc2440+, inside the executable text page)."""
import keystone
ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN)
CAVE=0xdc2440
M_HOOK=0x15e1b4; M_ORIG_TAIL=0x15e1b8; M_NOBREAK=0x15e238; M_BREAK=0x15e24c
B_HOOK=0x1591c0; B_ORIG_TAIL=0x1591c4; B_NOBREAK=0x159278; B_BREAK=0x15928c
def asm(src,addr):
    enc,n=ks.asm(src,addr); return bytes(enc)
MEASURE=f'''
    cmp w28,#0x20
    b.lo m_orig
    cmp w28,#0x7f
    b.hi m_orig
    b.eq m_orig
    cmp w28,#0x20
    b.eq m_space
    fcmp s5,s8
    b.ge m_orig
    b m_nobreak
m_orig:
    ldr s16,[x19]
    b m_orig_tail
m_space:
    fcmp s5,#0.0
    b.le m_nobreak
    sub sp,sp,#0x30
    stp x10,x11,[sp]
    stp x12,x13,[sp,#0x10]
    stp d17,d18,[sp,#0x20]
    fmul s16,s2,s6
    fadd s16,s5,s16
    add x10,x21,#1
    adrp x11,#0x183c000
    ldr x11,[x11,#0x218]
m_loop:
    ldrb w12,[x10],#1
    sub w13,w12,#0x21
    cmp w13,#0x5e
    b.hi m_done
    add w13,w13,#1
    ldr s17,[x11,w13,uxtw #2]
    fmul s17,s2,s17
    fadd s16,s16,s17
    b m_loop
m_done:
    add x12,x21,#2
    cmp x10,x12
    b.eq m_fits2
    fcmp s16,s8
    b.gt m_brk
m_fits2:
    ldp x10,x11,[sp]
    ldp x12,x13,[sp,#0x10]
    ldp d17,d18,[sp,#0x20]
    add sp,sp,#0x30
m_nobreak:
    b {M_NOBREAK:#x}
m_brk:
    ldp x10,x11,[sp]
    ldp x12,x13,[sp,#0x10]
    ldp d17,d18,[sp,#0x20]
    add sp,sp,#0x30
    b {M_BREAK:#x}
m_orig_tail:
    b {M_ORIG_TAIL:#x}
'''
BUILD=f'''
    cmp w8,#0x20
    b.lo b_orig
    cmp w8,#0x7f
    b.hi b_orig
    b.eq b_orig
    cmp w8,#0x20
    b.eq b_space
    fcmp s0,s8
    b.ge b_orig
    b b_fits
b_orig:
    ldr s15,[x23]
    b b_orig_tail
b_space:
    ldr s18,[x19,#8]
    fcmp s0,s18
    b.le b_fits
    sub sp,sp,#0x30
    stp x10,x11,[sp]
    stp x12,x13,[sp,#0x10]
    stp d16,d17,[sp,#0x20]
    ldr s16,[x19,#0x20]
    fmul s17,s12,s16
    fadd s17,s0,s17
    add x10,x25,#1
    adrp x11,#0x183c000
    ldr x11,[x11,#0x218]
b_loop:
    ldrb w12,[x10],#1
    sub w13,w12,#0x21
    cmp w13,#0x5e
    b.hi b_done
    add w13,w13,#1
    ldr s18,[x11,w13,uxtw #2]
    fmul s18,s18,s16
    fadd s17,s17,s18
    b b_loop
b_done:
    add x12,x25,#2
    cmp x10,x12
    b.eq b_fits2
    fcmp s17,s8
    b.gt b_brk
b_fits2:
    ldp x10,x11,[sp]
    ldp x12,x13,[sp,#0x10]
    ldp d16,d17,[sp,#0x20]
    add sp,sp,#0x30
b_fits:
    mov w21,#1
    b {B_NOBREAK:#x}
b_brk:
    ldp x10,x11,[sp]
    ldp x12,x13,[sp,#0x10]
    ldp d16,d17,[sp,#0x20]
    add sp,sp,#0x30
    b {B_BREAK:#x}
b_orig_tail:
    b {B_ORIG_TAIL:#x}
'''
def build(cave=CAVE):
    m=cave; mc=asm(MEASURE,m)
    b=(m+len(mc)+15)&~15; bc=asm(BUILD,b)
    return bytes(mc)+b'\0'*(b-m-len(mc))+bytes(bc),m,b
def patches():
    blob,m,b=build()
    return {CAVE:blob, M_HOOK:asm(f'b {m:#x}',M_HOOK), B_HOOK:asm(f'b {b:#x}',B_HOOK)}
if __name__=='__main__':
    blob,m,b=build(); print(len(blob),hex(m),hex(b))
