"""DQH2 message window (0x9a8700) port of the PS4 behaviour: wrap at the box width (flag + width), 192 glyph slots, line count from the drawn quads.
Test patch only (S11). Caves in free zero padding: 0xdc25d0 (line count), 0xdc2fa8 (width)."""
import keystone
ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN)
def asm(src,addr):
    enc,n=ks.asm(src,addr); return bytes(enc)
CAVE_LINES=0xdc25d0; CAVE_W=0xdc2fa8
FN=0x9a8700
def patches(slots=192):
    P={}
    def put(a,src): P[a]=asm(src,a)
    put(0x9a8724,'sub sp, sp, #3, lsl #12')
    put(0x9a8728,'sub sp, sp, #0x650')
    put(0x9a8e90,'add sp, sp, #3, lsl #12')
    put(0x9a8e94,'add sp, sp, #0x650')
    put(0x9a89ac,f'mov w28, #{slots*0x48:#x}')
    put(0x9a8b78,f'mov w3, #{slots:#x}')
    put(0x9a8b58,'strb w23, [x27, x9]')
    # width = box width - 2 * padding (PS4: [a2] - 2*[a4]); fall back to the old value when not positive
    put(0x9a8adc,f'b {CAVE_W:#x}')
    P[CAVE_W]=asm(f'''
        ldr x13, [sp, #0x30]
        ldr s16, [x13]
        ldr x13, [sp, #0x38]
        ldr s17, [x13]
        fadd s17, s17, s17
        fsub s16, s16, s17
        fcmp s16, #0.0
        b.le old
        fmov s17, #2.0
        fadd s16, s16, s17
        fmov w11, s16
        b back
    old:
        mov w11, #0x44f00000
    back:
        b 0x9a8ae0
    ''',CAVE_W)
    # line count from the drawn quads (new line = y at least 1.0 below the previous glyph), returned as height = lines * line pitch
    put(0x9a8d24,f'bl {CAVE_LINES:#x}')
    P[CAVE_LINES]=asm('''
        ldr w9, [x19, #0x74]
        str wzr, [x29, #-0x68]
        cbz w9, zero
        add x10, sp, #0x7c
        ldr s16, [x10]
        mov w11, #1
        mov w12, #1
        fmov s18, #1.0
    loop:
        cmp w12, w9
        b.ge done
        add x10, x10, #0x48
        ldr s17, [x10]
        fadd s19, s16, s18
        fcmp s17, s19
        b.lt same
        add w11, w11, #1
    same:
        fmov s16, s17
        add w12, w12, #1
        b loop
    done:
        scvtf s17, w11
        ldr s18, [x19, #0x80]
        fmul s17, s17, s18
        stur s17, [x29, #-0x64]
        ret
    zero:
        stur wzr, [x29, #-0x64]
        ret
    ''',CAVE_LINES)
    return P
if __name__=='__main__':
    P=patches()
    for a,b in sorted(P.items()): print(hex(a),len(b))
