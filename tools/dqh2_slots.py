"""DQH2 hero-select slot expansion (stage 1: hero descriptions).

The hero-select screen object (alloc at 0xa9ba24, 0x51b98 bytes) holds two panels (stride 0xcf0, first at obj+0x48). The last
member of each panel is a 42-quad glyph array at panel+0x120, drawn with capacity 42 by 0xad648c. The PS4 release draws the same
text with capacity 378, so the Switch descriptions had to be shortened. Here:
  * the object is allocated 0x1b00*2 bytes larger; two 96-quad arrays are appended at obj+0x51ba0 and obj+0x536a0,
  * a cave after the constructor copies the (already initialised) panel quad into every new quad and hides the old 42 quads,
  * the builder call picks the new array (flag w24 = 1 for panel 0) and passes capacity 96,
  * the panel draw-list registration (0xa9f418) gets two extra entries for the new arrays.
Cave: zero padding after the PLT (0xdc2e00..0xdc3000)."""
import keystone
ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN)
CAVE=0xdc2e00
OBJ_OLD=0x51b98
CAP=96
QS=0x48
ASZ=CAP*QS                     # 0x1b00
TD0=0x51ba0                    # new array for panel 0 (Lazarel)
TD1=TD0+ASZ                    # new array for panel 1 (Teresa)
OBJ_NEW=TD1+ASZ                # 0x551a0 (16-aligned)
ALLOC_MOVK=0xa9ba10            # movk w1,#0x1b98  -> new low half
INIT_HOOK=0xa9ba3c             # bl 0x7b9900 (after the constructors)
INIT_CONT=0xa9ba40
CALL_HOOK=0xad6864             # add x1,x19,#0x120 ; mov w3,#0x2a
CALL_CONT=0xad686c
REG_HOOK=0xa9f474              # str xzr,[x11,#0x18]  (end of the panel draw-list registration)
REG_CONT=0xa9f478
# ---- stage 2: name prompts (heading arrays of the two prompt sub-objects obj+0x24b8 and obj+0x3b260) ----------------------------
CAVE2=0xdc2780                 # free zero padding between the dqh2 word-wrap cave (ends 0xdc275c) and the dlc cave (0xdc2c00)
P_CAP=40                       # glyph capacity of the new prompt heading arrays (PS4 text is 36 glyphs)
import os as _os
N_CAP=7 if _os.environ.get('DQH_S6','1')=='1' else 0   # stage 2b: 7 relocated hero-name quads appended after the heading quads of each prompt instance
P_HSZ=P_CAP*QS                 # 0xb40 = heading range only
P_ASZ=(P_CAP+N_CAP)*QS         # whole new array per instance
N_OLD=0x1b30                   # the v1.06 name array (7 quads) inside the sub-object; it overlaps quad 5 of the side-cell array
SUB_A=0x24b8; SUB_B=0x3b260    # the two prompt sub-objects inside the hero-select object
P_ARR_A=OBJ_NEW                # new heading array for instance A (0x551a0)
P_HDR=P_ARR_A+P_ASZ            # 16-byte header holding the marker that identifies instance B
P_ARR_B=P_HDR+0x10
OBJ_NEW2=P_ARR_B+P_ASZ         # 0x56830
P_MAGIC=0x51504d44
P_OLD=0x1d28                   # old heading array offset inside the sub-object (20 quads)
# ---- stage 3: button guide labels (three 5-quad arrays at obj+0x26e98/0x27000/0x27168, drawn by 0xaa0030) -------------------------
CAVE3=0xdc2d10                 # after the dlc cave (ends 0xdc2d0c), before the slots init cave (0xdc2e00); stage 3 caves are 0xe8 bytes
B_CAP=16                       # capacity per label (PS4 labels are 7, 8 and 14 glyphs)
B_ASZ=B_CAP*QS                 # 0x480
B_OLD=0x26e98                  # first old label array
B_HDR=0x26e30                  # draw-list element in front of the old arrays (0x68 bytes, registered separately now)
B_ARR=[OBJ_NEW2,OBJ_NEW2+B_ASZ,OBJ_NEW2+2*B_ASZ]
OBJ_NEW3=OBJ_NEW2+3*B_ASZ      # 0x575b0
def asm(src,addr):
    enc,n=ks.asm(src,addr); return bytes(enc)
def _mov(reg,val):
    return f'mov {reg},#{val&0xffff:#x}\n movk {reg},#{(val>>16)&0xffff:#x},lsl #16\n'
def build():
    out={}
    a=CAVE
    # ---- init cave -------------------------------------------------------------------------------------------------
    import os
    sub=os.environ.get('DQH_S2','a')   # init cave variant. DEFAULT 'a' = detour only (validated, test_6b). Diagnostics: b=detour+copy, c=detour+hide, ''=copy+hide (freezes, do not use)
    s4=os.environ.get('DQH_S4','1')=='1'   # stage 2 (name prompts); default off until validated in game
    pre=f'''
    {_mov('x16',P_HDR)}
    add x16,x20,x16
    {_mov('w17',P_MAGIC)}
    str w17,[x16]
''' if s4 else ''
    init=f'''
    stp x0,x1,[sp,#-0x40]!
    stp x2,x3,[sp,#0x10]
    stp x4,x5,[sp,#0x20]
    stp x6,x7,[sp,#0x30]
    mov x2,#0
panel:
    mov x3,#0xcf0
    madd x3,x2,x3,x20
    add x4,x3,#0x48
    add x4,x4,#0x120
    mov x5,#{ASZ:#x}
    madd x5,x2,x5,x20
    {_mov('x1',TD0)}
    add x5,x5,x1
    mov w1,#{CAP}
copy:
    ldp x6,x7,[x4]
    stp x6,x7,[x5]
    ldp x6,x7,[x4,#0x10]
    stp x6,x7,[x5,#0x10]
    ldp x6,x7,[x4,#0x20]
    stp x6,x7,[x5,#0x20]
    ldp x6,x7,[x4,#0x30]
    stp x6,x7,[x5,#0x30]
    ldr x6,[x4,#0x40]
    str x6,[x5,#0x40]
    add x5,x5,#0x48
    subs w1,w1,#1
    b.ne copy
    mov w1,#42
    mov x6,x4
hide:
    ldr w7,[x6,#8]
    orr w7,w7,#0x80
    str w7,[x6,#8]
    add x6,x6,#0x48
    subs w1,w1,#1
    b.ne hide
    add x2,x2,#1
    cmp x2,#2
    b.ne panel
    ldp x6,x7,[sp,#0x30]
    ldp x4,x5,[sp,#0x20]
    ldp x2,x3,[sp,#0x10]
    ldp x0,x1,[sp],#0x40
    bl 0x7b9900
    b {INIT_CONT:#x}
'''
    if sub=='a':
        init=pre+'''
    bl 0x7b9900
    b %#x
''' % INIT_CONT
    elif sub in ('b','c'):
        keep='copy' if sub=='b' else 'hide'
        lines=init.split('\n'); res=[]; skip=None
        # drop the unwanted loop body: remove lines of the other loop (copy: from 'copy:' to 'b.ne copy'; hide likewise)
        drop='hide' if sub=='b' else 'copy'
        i=0
        while i<len(lines):
            if lines[i].strip()==drop+':':
                while not lines[i].strip().startswith('b.ne '+drop): i+=1
                i+=1; continue
            res.append(lines[i]); i+=1
        init='\n'.join(res)
    b=asm(init,a); out[a]=b; init_addr=a; a+=(len(b)+15)&~15
    # ---- builder call cave ----------------------------------------------------------------------------------------
    k0=TD0-0x48; k1=TD1-0x48-0xcf0
    s3=os.environ.get('DQH_S3','b')   # DEFAULT 'b' (validated, test_6b): old quads never touched, draw range cut to panel headers, new arrays filled lazily from constructed old quad 0. 'a' = lazy hide variant (test_6a, also passes)
    lazy='''
    add x15,x19,#0x120
    mov w14,#42
lh:
    ldr w13,[x15,#8]
    orr w13,w13,#0x80
    str w13,[x15,#8]
    add x15,x15,#0x48
    subs w14,w14,#1
    b.ne lh
''' if s3=='a' else ''
    # lazy template copy (diagnostic S3=a/b): the old quads are only constructed after the init hook runs (vtable at +0 is null at
    # hook time), so the new array is filled from old quad 0 on the first builder call (only when its vtable slot differs from old quad 0's)
    lazycopy='''
    ldr x13,[x1]
    ldr x14,[x19,#0x120]
    cmp x13,x14
    b.eq lc_done
    add x15,x19,#0x120
    mov x11,x1
    mov w12,#%d
lc_loop:
    ldp x13,x14,[x15]
    stp x13,x14,[x11]
    ldp x13,x14,[x15,#0x10]
    stp x13,x14,[x11,#0x10]
    ldp x13,x14,[x15,#0x20]
    stp x13,x14,[x11,#0x20]
    ldp x13,x14,[x15,#0x30]
    stp x13,x14,[x11,#0x30]
    ldr x13,[x15,#0x40]
    str x13,[x11,#0x40]
    add x11,x11,#0x48
    subs w12,w12,#1
    b.ne lc_loop
lc_done:
''' % CAP if s3 in ('a','b') else ''
    call=f'''{lazy}
    cbz w24,p1
    {_mov('x16',k0)}
    b done
p1:
    {_mov('x16',k1)}
done:
    add x1,x19,x16
    {lazycopy}
    mov w3,#{CAP}
    b {CALL_CONT:#x}
'''
    b=asm(call,a); out[a]=b; call_addr=a; a+=(len(b)+15)&~15
    # ---- draw-list registration cave ---------------------------------------------------------------------------------
    reg=f'''
    str xzr,[x11,#0x18]
    mov w2,#0xc0a8
    mov w3,#0xc0d0
    mov w4,#0xc0b4
    {_mov('x5',TD0)}
    mov w6,#2
    mov x13,#{ASZ:#x}
rloop:
    ldr x11,[x8,x2]
    add x7,x19,x5
    str x7,[x11]
    add x7,x7,x13
    str x7,[x11,#8]
    ldr w7,[x8,x3]
    cmp w7,#6
    csinv w7,w7,wzr,lo
    str w7,[x11,#0x10]
    add x7,x11,#0x18
    str x7,[x8,x2]
    ldp w10,w12,[x9]
    add w10,w10,#1
    add w12,w12,w13
    str w10,[x9]
    str w12,[x8,x4]
    str xzr,[x7]
    add x5,x5,x13
    subs w6,w6,#1
    b.ne rloop
    b {REG_CONT:#x}
'''
    if s3=='b':
        def blk(start,size,lbl):
            return f'''
    ldr x11,[x8,x2]
    {start}
    add x7,x19,x5
    str x7,[x11]
    mov x13,#{size:#x}
    add x7,x7,x13
    str x7,[x11,#8]
    ldr w7,[x8,x3]
    cmp w7,#6
    csinv w7,w7,wzr,lo
    str w7,[x11,#0x10]
    add x7,x11,#0x18
    str x7,[x8,x2]
    ldp w10,w12,[x9]
    add w10,w10,#1
    add w12,w12,w13
    str w10,[x9]
    str w12,[x8,x4]
    str xzr,[x7]
'''
        reg='''
    str xzr,[x11,#0x18]
    mov w2,#0xc0a8
    mov w3,#0xc0d0
    mov w4,#0xc0b4
'''+blk(_mov('x5',0x48+0xcf0),0x120,'h1')+blk(_mov('x5',TD0),ASZ,'t0')+blk(_mov('x5',TD1),ASZ,'t1')+f'''
    b {REG_CONT:#x}
'''
    b=asm(reg,a); out[a]=b; reg_addr=a; a+=len(b)
    assert a<=0xdc3000,hex(a)
    if s4:
        def getnew(tag,o='x19'):
            nf=f'''
    {_mov('x15',N_OLD)}
    add x15,{o},x15
    mov w17,#{N_CAP}
fn{tag}:
    ldp q16,q17,[x15]
    stp q16,q17,[x16]
    ldp q16,q17,[x15,#0x20]
    stp q16,q17,[x16,#0x20]
    ldr x12,[x15,#0x40]
    str x12,[x16,#0x40]
    add x16,x16,#0x48
    subs w17,w17,#1
    b.ne fn{tag}
''' if N_CAP else ''
            return f'''
    {_mov('x16',(P_ARR_B-SUB_B)-0x10)}
    add x16,{o},x16
    ldr w17,[x16]
    {_mov('w15',P_MAGIC)}
    cmp w17,w15
    b.ne ga{tag}
    {_mov('x12',P_ARR_B-SUB_B)}
    add x12,{o},x12
    b gd{tag}
ga{tag}:
    {_mov('x12',P_ARR_A-SUB_A)}
    add x12,{o},x12
gd{tag}:
    ldr x16,[x12]
    {_mov('x15',P_OLD)}
    add x15,{o},x15
    ldr x17,[x15]
    cmp x16,x17
    b.eq fd{tag}
    mov x16,x12
    mov w17,#{P_CAP}
fl{tag}:
    ldp q16,q17,[x15]
    stp q16,q17,[x16]
    ldp q16,q17,[x15,#0x20]
    stp q16,q17,[x16,#0x20]
    ldr x12,[x15,#0x40]
    str x12,[x16,#0x40]
    add x16,x16,#0x48
    subs w17,w17,#1
    b.ne fl{tag}
{nf}    sub x12,x16,#{P_ASZ:#x}
fd{tag}:
'''
        a2=CAVE2
        b2=asm(getnew('b')+f'''
    mov x1,x12
    mov w3,#{P_CAP}
    b 0xaa7a88
''',a2); out[a2]=b2; pcall=a2; a2+=len(b2)
        b3=asm(getnew('r')+'''
    b 0xa75adc
''',a2); out[a2]=b3; preg=a2; a2+=len(b3)
        assert a2<=0xdc2be0,hex(a2)
        if N_CAP:
            n1=asm(getnew('n','x9')+f'''
    add x1,x12,#{P_HSZ:#x}
    b 0xaa7f14
''',a2); out[a2]=n1; ncall=a2; a2+=len(n1)
            n2=asm('    ldr x9,[sp,#8]\n'+getnew('p','x9')+f'''
    sub x8,x8,x9
    add x22,x12,x8
    add x22,x22,#{P_HSZ:#x}
    b 0xaa8080
''',a2); out[a2]=n2; npl=a2; a2+=len(n2)
            n3=asm('    str x12,[sp,#-16]!\n'+getnew('q','x19')+f'''
    add x14,x12,#{P_HSZ:#x}
    ldr x12,[sp],#16
    b 0xa75c54
''',a2); out[a2]=n3; nreg=a2; a2+=len(n3)
            out[0xaa7f10]=asm(f'b {ncall:#x}',0xaa7f10)      # was add x1,x9,x8 (name glyph builder: x1 = relocated name array)
            out[0xaa807c]=asm(f'b {npl:#x}',0xaa807c)        # was add x22,x8,x9 (name placeholders: base + typed count * 0x48)
            out[0xa75c50]=asm(f'b {nreg:#x}',0xa75c50)       # was add x14,x19,x14 (name quads draw-list begin)
            out[0xa75cbc]=asm('cmp x10,#0x1f8',0xa75cbc)     # was cmp x10,#0x1b0 (6 quads) -> 7 quads
        out[0xaa7a80]=asm(f'b {pcall:#x}',0xaa7a80)       # was mov w8,#0x1d28 (builder call: x1 = new array, w3 = 40)
        out[0xa75ad8]=asm(f'b {preg:#x}',0xa75ad8)         # was add x12,x19,x12 (draw-list begin)
        out[0xa75ae0]=asm(f'add x12,x12,#{P_HSZ:#x}',0xa75ae0)   # was #0x5a0 (range end)
        out[0xa75b20]=asm(f'add w13,w14,#{P_HSZ:#x}',0xa75b20)   # was #0x5a0 (byte count)
    s5=os.environ.get('DQH_S5','1')=='1'     # stage 3 (button guide); needs stage 2 (DQH_S4=1); default off until validated in game
    if s5:
        assert s4,'stage 3 needs stage 2'
        a3=CAVE3
        c1=asm(f'''
    {_mov('x16',B_ARR[0])}
    add x16,x20,x16
    ldr x17,[x16]
    {_mov('x15',B_OLD)}
    add x15,x20,x15
    ldr x14,[x15]
    cmp x17,x14
    b.eq cd
    mov x17,x16
    mov w13,#{3*B_CAP}
cl:
    ldp q16,q17,[x15]
    stp q16,q17,[x17]
    ldp q16,q17,[x15,#0x20]
    stp q16,q17,[x17,#0x20]
    ldr x14,[x15,#0x40]
    str x14,[x17,#0x40]
    add x17,x17,#0x48
    subs w13,w13,#1
    b.ne cl
cd:
    mov x1,x16
    b 0xaa01ec
''',a3); out[a3]=c1; k1=a3; a3+=len(c1)
        c2=asm(f'''
    {_mov('x1',B_ARR[1])}
    add x1,x20,x1
    b 0xaa02b8
''',a3); out[a3]=c2; k2=a3; a3+=len(c2)
        c3=asm(f'''
    {_mov('x1',B_ARR[2])}
    add x1,x20,x1
    b 0xaa0444
''',a3); out[a3]=c3; k3=a3; a3+=len(c3)
        c4=asm(f'''
    str xzr,[x11,#0x18]
    mov w2,#0xc0a8
    mov w3,#0xc0d0
    mov w4,#0xc0b4
    mov w9,#0xc0b0
    add x9,x8,x9
    ldr x11,[x8,x2]
    {_mov('x5',B_ARR[0])}
    add x7,x20,x5
    str x7,[x11]
    {_mov('x13',3*B_ASZ)}
    add x7,x7,x13
    str x7,[x11,#8]
    ldr w7,[x8,x3]
    cmp w7,#6
    csinv w7,w7,wzr,lo
    str w7,[x11,#0x10]
    add x7,x11,#0x18
    str x7,[x8,x2]
    ldp w10,w12,[x9]
    add w10,w10,#1
    add w12,w12,w13
    str w10,[x9]
    str w12,[x8,x4]
    str xzr,[x7]
    b 0xaa04d0
''',a3); out[a3]=c4; k4=a3; a3+=len(c4)
        assert a3<=0xdc2e00,hex(a3)
        out[0xaa01e8]=asm(f'b {k1:#x}',0xaa01e8)      # was add x1,x20,x8 (label 1 array)
        out[0xaa02b4]=asm(f'b {k2:#x}',0xaa02b4)      # was add x1,x20,#0x27,lsl #12 (label 2 array)
        out[0xaa0440]=asm(f'b {k3:#x}',0xaa0440)      # was add x1,x20,x8 (label 3 array)
        for ia in (0xaa01b0,0xaa02f4,0xaa0338): out[ia]=asm(f'mov w3,#{B_CAP}',ia)   # was mov w3,#5
        out[0xaa0484]=asm('add x13,x13,#0x68',0xaa0484)   # was #0x4a0: registered range = the 0x68-byte header element only
        out[0xaa04c4]=asm('add w10,w12,#0x68',0xaa04c4)   # was #0x4a0 (byte count)
        out[0xaa04cc]=asm(f'b {k4:#x}',0xaa04cc)      # was str xzr,[x11,#0x18]: cave appends the new label arrays
    if os.environ.get('DQH_S7','1')=='1':   # stage 4: hero/cousin plate: role array 8->7 quads, name array moved from +0x310 to +0x2c8 and 6->7 quads (plate = 14 quads at +0xd0..+0x4c0, registered as one range)
        out[0xad6b54]=asm('mov w3,#7',0xad6b54)            # was mov w3,#8 (role label capacity)
        out[0xad6bd4]=asm('add x1,x20,#0x2c8',0xad6bd4)    # was add x1,x20,#0x310 (name array)
        out[0xad6bd8]=asm('mov w3,#7',0xad6bd8)            # was mov w3,#6 (name capacity)
    import os
    lvl=int(os.environ.get('DQH_S1','4'))   # test switch: 0 off, 1 alloc, 2 +init, 3 +builder redirect, 4 all (default)
    if lvl>=2: out[INIT_HOOK]=asm(f'b {init_addr:#x}',INIT_HOOK)
    if lvl>=3: out[CALL_HOOK]=asm(f'b {call_addr:#x}',CALL_HOOK)
    if lvl>=4: out[REG_HOOK]=asm(f'b {reg_addr:#x}',REG_HOOK)
    # allocation size: movz w1,#5,lsl16 stays; movk low half = OBJ_NEW-0x50000
    assert 0x50000<=OBJ_NEW<0x60000
    if s3=='b': out[0xa9f428]=asm('mov w14,#0x120',0xa9f428)   # original range = panel 0 header only
    _sz=OBJ_NEW3 if s5 else (OBJ_NEW2 if s4 else OBJ_NEW)
    assert 0x50000<=_sz<0x60000
    if lvl>=1: out[ALLOC_MOVK]=asm(f'movk w1,#{_sz-0x50000:#x}',ALLOC_MOVK)
    if lvl<2:  # caves unused
        for k in [k for k in out if CAVE<=k<0xdc3000]: del out[k]
    return out
if __name__=='__main__':
    o=build()
    for k,v in sorted(o.items()): print(hex(k),len(v))
    print(hex(OBJ_NEW))
