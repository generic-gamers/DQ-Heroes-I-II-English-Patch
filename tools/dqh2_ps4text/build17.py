import pickle,struct,keystone,capstone,sys,re
ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN); cs=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
IMG=open('/home/claude/w/pt/main_upd.bin','rb').read()
def asm(src,a): return bytes(ks.asm(src,a)[0])
def ins(a): return list(cs.disasm(IMG[a:a+4],a))[0]
P={}
def rep(a,old,new):
    i=ins(a); got=f'{i.mnemonic} {i.op_str}'
    assert got.replace(' ','')==old.replace(' ',''),(hex(a),got,old)
    b=asm(new,a); assert len(b)==4,(hex(a),new); assert a not in P; P[a]=b
CB=0x8c1088; CE=0x8c2478
code=open('/tmp/w/port/port.bin','rb').read()
import subprocess
SYM={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output(['llvm-nm','/tmp/w/port/port.elf']).decode().splitlines()}
P[CB]=code; cur=CB+len(code); cur=(cur+15)&~15
def cave(src):
    global cur
    b=asm(src,cur); a=cur; assert a+len(b)<=CE; P[a]=b; cur=a+len(b); return a
# 1 duplicate builder forwards to the main one
rep(0x8c1080,'sub sp, sp, #0x190','mov w4, wzr'); rep(0x8c1084,'str d14, [sp, #0xf0]','b #0x8af9dc')
# 2 builder / draw wrappers
rep(0x8af9dc,'sub sp, sp, #0x1b0',f'b #{SYM["entry_builder"]}'); rep(0x908c3c,'sub sp, sp, #0x80',f'b #{SYM["entry_draw"]}')
# 3 letter width follows the font width (PS4), so condensed text does not overlap
def rep_ship(a,old,new): rep(a,old,new)
rep(0x8b0758,'ldr x10, [sp, #0x58]','ldr x10, [sp, #0x80]'); rep(0x8b09c0,'ldr x8, [sp, #0x58]','ldr x8, [sp, #0x80]')
rep(0x9082e8,'movk w8, #0x7e5c','movk w8, #0x7e54')
# 4 dialogue window: 384 letters, wrap and fit when the text is set
rep(0x9a8724,'sub sp, sp, #2, lsl #12','sub sp, sp, #6, lsl #12'); rep(0x9a8728,'sub sp, sp, #0x450','sub sp, sp, #0xc50')
rep(0x9a8e90,'add sp, sp, #2, lsl #12','add sp, sp, #6, lsl #12'); rep(0x9a8e94,'add sp, sp, #0x450','add sp, sp, #0xc50')
rep(0x9a89ac,'mov w28, #0x2400','mov w28, #0x6c00'); rep(0x9a8b78,'mov w3, #0x80','mov w3, #0x180')
rep(0x9a896c,'adrp x8, #0x183a000',f'b #{SYM["entry_msg"]}')
# 5 cutscene subtitles: 85% width, no forced capital
rep(0x90b2d8,'fmov s0, wzr',f'b #{SYM["entry_sub"]}'); rep(0x90b43c,'strb w23, [x21, x9]','strb wzr, [x21, x9]')
# 6 title menu: PS4 window width (484 px instead of 296, text size unchanged)
rep(0x916f18,'add w10, w9, #0x880, lsl #12','add w10, w9, #0xe60, lsl #12')
rep(0x916f34,'mov w9, #0x1c4','mov w9, #0x280'); rep(0x916f4c,'mov w9, #0x43940000','mov w9, #0x43f20000')
# 7 capital first letter (state+0x27e9b; one-shot bytes at +0x27ed6 draw / +0x27ed7 measure)
U='''    movz w16,#0x%x
    movk w16,#2,lsl #16
    ldrb w17,[%s,x16]
    cbz w17,1f
    strb wzr,[%s,x16]
'''
def upA(reg,ch,off,back,tail):
    return cave(f'''
    movz w16,#{off}
    movk w16,#2,lsl #16
    ldrb w17,[{reg},x16]
    cbz w17,skip
    strb wzr,[{reg},x16]
    sub w17,{ch},#0x61
    cmp w17,#0x19
    b.hi skip
    sub {ch},{ch},#0x20
skip:
    {tail}
    b #{back}''')
def upM(reg,ch,off,back,tail):
    return cave(f'''
    movz w16,#{off}
    movk w16,#2,lsl #16
    ldrb w17,[{reg},x16]
    cbz w17,skip
    strb wzr,[{reg},x16]
    movz w16,#0xc3a0
    sub w17,{ch},w16
    cmp w17,#0x1e
    b.hi skip
    cmp w17,#0x17
    b.eq skip
    sub {ch},{ch},#0x20
skip:
    {tail}
    b #{back}''')
D=0x7ed6; M=0x7ed7
rep(0x8afcac,'mov w8, wzr','b #%d'%cave(f'''
    movz w16,#0x7e9b
    movk w16,#2,lsl #16
    ldrb w17,[x19,x16]
    movz w16,#{D}
    movk w16,#2,lsl #16
    strb w17,[x19,x16]
    mov w8,wzr
    b #0x8afcb0'''))
rep(0x8b0034,'subs w8, w28, #0x20','b #%d'%upA('x19','w28',D,0x8b0038,'subs w8,w28,#0x20'))
rep(0x8b000c,'mov x0, x19','b #%d'%upM('x19','w28',D,0x8b0010,'mov x0,x19'))
rep(0x8b5ea4,'adrp x9, #0x1002000','b #%d'%cave(f'''
    movz w16,#{M}
    movk w16,#2,lsl #16
    strb w4,[x0,x16]
    adrp x9,#0x1002000
    b #0x8b5ea8'''))
rep(0x8b64c8,'subs w8, w24, #0x20','b #%d'%upA('x21','w24',M,0x8b64cc,'subs w8,w24,#0x20'))
rep(0x8b64dc,'mov x0, x21','b #%d'%upM('x21','w24',M,0x8b64e0,'mov x0,x21'))
# 8 hero / cousin names: 12 letters instead of 6 (same table, 8 bytes per letter: u16 glyph, u16 bytes, float width)
rep(0x907920,'add x9, x21, x19, lsl #4','add x9, x21, x19, lsl #3')
rep(0x90792c,'stp w23, w28, [x9]','orr w0, w0, w28, lsl #16'); rep(0x907930,'stp w0, w8, [x9, #8]','stp w0, w8, [x9]')
for a in (0x9076e8,0x907718,0xa9a5a4,0xa9a5d4): rep(a,'mov w2, #6','mov w2, #0xc')
def ren(a,old,new):
    i=ins(a); assert old in i.op_str,(hex(a),i.op_str); rep(a,f'{i.mnemonic} {i.op_str}',f'{i.mnemonic} {i.op_str.replace(old,new)}')
for a in (0x8b0b28,0x8b0b4c,0x8b0c04,0x8b0c28,0x8b0cc4,0x8b0ce8,0x8b0d9c,0x8b0dbc,0x9081d8,0x9081f8,0x908244,0x908260,0x8b60b0,0x8b6124,0x8b6184,0x8b61a0):
    ren(a,'#4','#3')
for a in (0x8b0b30,0x8b0c30,0x8b0cc8,0x8b5f34,0x8b60b4): ren(a,'#0x7ef0','#0x7ee8')
for a in (0x8b0b54,0x8b0c0c,0x8b0cec,0x8b6128): ren(a,'#0x7f50','#0x7f48')
for a in (0x8b0da0,0x8b6188,0x9081dc): ren(a,'#0x7eec','#0x7ee4')
for a in (0x8b0dc0,0x8b61a4,0x9081fc): ren(a,'#0x7f4c','#0x7f44')
ren(0x90824c,'#0x7ee8','#0x7ee6'); ren(0x908268,'#0x7f48','#0x7f46')
rep(0x8b0dc4,'ldr w8, [x8, x9]','ldrh w8, [x8, x9]'); rep(0x8b61a8,'ldr w8, [x8, x9]','ldrh w8, [x8, x9]')
rep(0x908200,'ldr w8, [x8, x15]','ldrh w8, [x8, x15]'); rep(0x908270,'ldr w9, [x9]','ldrh w9, [x9]')
ren(0x8b5f1c,'#0x7f00','#0x7ef0'); ren(0x8b5f54,'#0x7f60','#0x7f50')
rep(0x8b6000,'add x13, x13, #0x10','add x13, x13, #8'); rep(0x8b6798,'add x13, x13, #0x10','add x13, x13, #8')
rep(0x8b6060,'ldur s0, [x15, #-0x10]','ldur s0, [x15, #-8]'); rep(0x8b60d4,'ldur s0, [x15, #-0x10]','ldur s0, [x15, #-8]')
rep(0x8b608c,'add x15, x15, #0x20','add x15, x15, #0x10'); rep(0x8b6100,'add x15, x15, #0x20','add x15, x15, #0x10')
# remaining setter in the hero-select screen
for a in range(0xa9b1c0,0xa9b230,4):
    i=ins(a)
    if i.mnemonic=='mov' and i.op_str=='w2, #6': rep(a,'mov w2, #6','mov w2, #0xc')
# 9 name entry screen: keyboard keys and the typed name are shown exactly as they are (no automatic capital)
rep(0xaa8504,'strb w22, [x8]','strb wzr, [x8]'); rep(0xaa83e4,'mov w4, #1','mov w4, wzr')
rep(0xaa7f04,'strb w10, [x0, x8]','strb wzr, [x0, x8]'); rep(0xaa7d98,'mov w4, #1','mov w4, wzr')
# 10 cutscene skip: the movie player waits at most 0.2 s for its audio buffers (endless wait = freeze in Eden, unpatched game too)
def repblk(a,end,src):
    new=asm(src,a); assert len(new)==end-a; assert a not in P; P[a]=new
repblk(0xc532b8,0xc532f0,'''
 mov w21,#200
lp:
 mov x0,x20
 bl #0xdc1870
 cbnz x0,got
 mov w0,#0x100000
 bl #0xdc1120
 subs w21,w21,#1
 b.gt lp
 b #0xc532f0
got:
 ldr w8,[x19,#0x430]
 subs w8,w8,#1
 str w8,[x19,#0x430]
 b.gt lp
 nop''')
# 11 movie resume after the skip question: the audio output is closed and opened again before it is restarted
# (in Eden a stopped audio output never plays again after StartAudioOut, so the movie stood still)
rep(0xc52cf8,'ldr w8, [x19, #0x434]','b #%d'%cave('''
    sub sp,sp,#0x20
    mov x0,x21
    bl #0xdc0840
    add x0,sp,#8
    bl #0xdc1db0
    ldr w8,[x19,#0x24]
    str w8,[sp,#8]
    add x1,sp,#8
    mov x0,x21
    bl #0xdc1030
    add sp,sp,#0x20
    ldr w8,[x19,#0x434]
    b #0xc52cfc'''))
# 12 windows that measure first: measure the wrapped text
for a in (0x8eb108,0x8f2d60,0xa1831c,0xac0ec0): rep(a,'bl #0x8b5e4c',f'bl #{SYM["entry_meas"]}')
# 16 leaving DQH2 destroys its heap: forget the storage of the extra letters
rep(0x7ba424,'bl #0xadf780',f'bl #{SYM["entry_free"]}')
# 17 sprite rectangles: these two texture sets carry the PS4 English artwork in the PS4 positions, but the Switch rectangles differ.
# The table is pointed at the artwork (texture files unchanged, nothing scaled).
def rect(base,k,old,new):
    a=base+16*k; f=list(struct.unpack_from('<8H',IMG,a)); assert f[1]==k and tuple(f[2:6])==tuple(old),(hex(a),f); assert a not in P
    f[2:6]=new; assert f[2]+f[4]<=f[6] and f[3]+f[5]<=f[7]; P[a]=struct.pack('<8H',*f)
# DQH2 battle atlas (entry 8769, texture 6): ring behind the enemy icon, "Skills", "Equipment", "Evac" (labels keep the Switch box size)
for k,o,n in ((152,(856,264,84,84),(732,320,84,84)),(156,(444,220,192,48),(492,272,192,48)),
              (157,(444,268,192,48),(780,272,192,48)),(158,(636,272,192,48),(492,320,192,48))): rect(0x104ab48,k,o,n)
# DQH1 world map (entry 5557, textures 2 and 3): place names; they are drawn centred with the size of the rectangle
import json,os
for k,o,n in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'d1_map_rects.json'))): rect(0x101c488,k,o,n)
# 18 DQH1: the same storage for letters beyond the capacity of an array (463 text calls, 147 of them with room for 8 letters)
assert SYM['entry_builder1']==0x8c10ec   # called by build1 in tools/namefmt/hook.S, which replaces the first instruction of 0x158db4
rep(0x1a8494,'sub sp, sp, #0x80',f'b #{SYM["entry_draw1"]}')
rep(0xaa244,'b #0x14f6c8',f'b #{SYM["entry_free1"]}')
# 19 DQH1 name entry prompt ("Please choose a name for your hero."): the number of letters put on the draw list was the text length in
# bytes / 2 (Japanese letters have two bytes), so only 17 of 35 were drawn. The array has room for 120.
rep(0x2ac32c,'lsr x9, x0, #1','mov x9, x0')
# 20 DQH1 save list heading "Adventure Log": centred on its plate (it was placed at the left edge of the 4 Japanese letters)
rep(0x2b315c,'stp w8, wzr, [x20, #0x40]','stp w8, w8, [x20, #0x40]'); rep(0x2b314c,'ldr s0, [x8, #0xcd4]','ldr s0, [x8, #0xdbc]')
# 13 (removed 25 Dec) 2D vertex stream 8192 -> 49152 vertices: did not stop the Eden device loss, original size kept
base=pickle.load(open('/tmp/w/base11a.pkl','rb'))
#    pieces of the older patch that are replaced below: word wrap of both games (28, 29) and the letter memory of the name prompts (31), each with its branch
_gone={0xdc2440,0xdc2680,0xdc2780,0xdc2848,0xdc2908,0xdc29cc,0xdc2a9c, 0x1591c0,0x15e1b4,0x8b0084,0xa75ad8,0xa75c50,0xaa7a80,0xaa7f10,0xaa807c}
assert _gone<={a for a,b in base}; base=[r for r in base if r[0] not in _gone]
# 15 Equipment page row labels ("Accessories"): 8 letters are reserved and built, but only 6 were put on the draw list (all 603 text
# calls checked: the only place that draws fewer letters than it builds)
rep(0x9632dc,'add x11, x21, #0x1b0','add x11, x21, #0x240'); rep(0x96331c,'add w12, w12, #0x1b0','add w12, w12, #0x240')
# 16 PS4 name forms (a/an, the, plurals, one/many, he/she): tools/namefmt. Needed by every text build with DQH_NAMEFORMS=1 (default).
import os
NAMEFMT=os.environ.get('DQH_NAMEFMT','/tmp/namefmt')     # output folder of tools/namefmt/mk.sh
if os.path.exists(NAMEFMT+'/namefmt.bin'):
    sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/namefmt'); import records as _nf
    for _a,_o,_n in _nf.records(NAMEFMT):
        assert _o is None or IMG[_a:_a+len(_o)]==_o,('unexpected program bytes',hex(_a)); assert _a not in P; P[_a]=_n
else: print('NOTE: tools/namefmt is not built; text tables with PS4 name forms must not be used with this program patch')
# 14 the shipped caves sat in the zero padding after the code (0xdc2440..0xdc2fa4). Ryujinx loads only the exact size of .text, so
# they were missing there and the game crashed (jump to 0xdc2c00). They move into code that nothing calls: exported zlib helpers
# (inflateSetDictionary..inflateCopy, crc32_combine, adler32_combine) and the rest of the 0x8c1088 area.
def relocate(recs):
    global cur
    PAD=(0xdc2430,0xdc3000); DATA=range(0xdc2ca8,0xdc2d0c)
    caves=sorted([(a,b) for a,b in recs if PAD[0]<=a<PAD[1]],key=lambda r:-len(r[1]))
    cur=(cur+3)&~3; free=[[0xc6ca7c,0xc6d054],[0xc6db74,0xc6dc30],[0xc6db74,0xc6db74],[cur,CE],[0xc6af28,0xc6b008],[0x188818,0x1888f0]]   # 0xc6df6c..0xc6e208: section 29
      # last two: inflateReset + inflatePrime; a function nothing refers to
    mp=[]
    for a,b in caves:
        n=(len(b)+3)&~3
        f=next(x for x in free if x[1]-x[0]>=n); mp.append((a,len(b),f[0])); f[0]+=n
    cur=free[3][0]
    def tr(x):
        for a,n,d in mp:
            if a<=x<a+n: return d+x-a
        assert not PAD[0]<=x<PAD[1],hex(x); return x
    def sx(v,n): return v-((v>>(n-1))<<n)
    def fix(a,b):
        out=bytearray(b); na=tr(a)
        if a%4 or a>=0xdc3000: return na,bytes(out)
        for k in range(0,len(b)&~3,4):
            p=a+k; q=na+k; w,=struct.unpack_from('<I',b,k); r=w
            if p in DATA: continue
            if w>>26 in(5,0x25): d=(tr(p+sx(w&0x3ffffff,26)*4)-q)>>2; assert -(1<<25)<=d<1<<25; r=w&~0x3ffffff|d&0x3ffffff
            elif w&0xff000010==0x54000000 or w&0x7e000000==0x34000000: d=(tr(p+sx((w>>5)&0x7ffff,19)*4)-q)>>2; assert -(1<<18)<=d<1<<18; r=w&~(0x7ffff<<5)|(d&0x7ffff)<<5
            elif w&0x7e000000==0x36000000: d=(tr(p+sx((w>>5)&0x3fff,14)*4)-q)>>2; assert -(1<<13)<=d<1<<13; r=w&~(0x3fff<<5)|(d&0x3fff)<<5
            elif w&0x3b000000==0x18000000: assert 0,('literal load',hex(p))
            elif w&0x1f000000==0x10000000:
                im=sx(((w>>5)&0x7ffff)<<2|(w>>29)&3,21)
                if w>>31: T=(p&~0xfff)+(im<<12); assert not 0xdc2000<=T<0xdc3000,hex(p); d=(T-(q&~0xfff))>>12
                else: d=tr(p+im)-q
                assert -(1<<20)<=d<1<<20; d&=0x1fffff; r=w&~(0x7ffff<<5|3<<29)|(d>>2)<<5|(d&3)<<29
            struct.pack_into('<I',out,k,r)
        return na,bytes(out)
    return [fix(a,b) for a,b in recs],mp
# 9 DQH1 dialogue box at the PS4 size (PS4 0x1f5520: 1152x192 at x 384, text width 31 letters; Switch 896x192 at x 512, 23 letters). The frame picture, name plate,
#   cursor and clipping area all follow this box. PS4 English needs up to 811 px in three lines; the Japanese box has 736.
D1W=(0x162330,0x162430,0x162b80,0x1cd004,0x200eb4,0x20b104,0x2215c8,0x252d58,0x252e50,0x252fe4,0x253624,0x2536c0,0x262954,0x2629f4,0x2630f8,0x289a80,0x293db4,0x2a2108,0x2a8694,0x2a8c08,0x2ad4ec)
D1X=(0x1618d8,0x162344,0x162444,0x162b94,0x1cd018,0x200ec8,0x20b120,0x2215e0,0x252d6c,0x252e64,0x253638,0x2536d4,0x262968,0x262a08,0x26310c,0x289a94,0x293dc8,0x2a211c,0x2a86a8,0x2a8c1c,0x2ad500)
def half(a,op,old,new):
    i=ins(a); r=i.op_str.split(',')[0]; exp=f'{r}, #{old<<16:#x}' if op=='movz' else f'{r}, #{old:#x}, lsl #16'
    assert (i.mnemonic,i.op_str)==({'movz':'mov','movk':'movk'}[op],exp),(hex(a),i.mnemonic,i.op_str)
    assert a not in P; P[a]=asm(f'{op} {r}, #{new:#x}, lsl #16',a)
for a in D1W: half(a,'movz',0x4460,0x4490)
half(0x1618cc,'movk',0x4460,0x4490)
for a in D1X: half(a,'movk',0x4400,0x43c0)
half(0x252ff4,'movz',0x4400,0x43c0)
# 10 DQH1 battle speech balloon (0x20d118) and one-line notice (0x20a14c) at the PS4 size
half(0x20d20c,'movk',0x4426,0x443b)                          # balloon width 664 -> 748 (PS4 0x1f7bc0)
rep(0x20d220,'mov x10, #0x4210000000000000','movz x10, #0x41c0, lsl #48')   # text 24 px below the top (was 36)
rep(0x20d25c,'mov w8, #0x41400000','movz w8, #0x40c0, lsl #16')             # 6 px between the lines (was 12)
rep(0x20d278,'mov w8, #2','mov w8, #3')                                      # three lines (was two)
half(0x20a1a0,'movz',0x4410,0x4430); half(0x20a1c4,'movk',0x4428,0x4418)     # notice 576 -> 704 wide, x 672 -> 608 (PS4 0x1f4500)
# 21 DQH2 battle balloon (0x9a7cf8) at the PS4 size (PS4 0x9d0fe0): 772x126 instead of 688x114, three lines instead of two. Before, longer text was squeezed
#    into two lines with narrow letters (226 of 1,295 battle lines). The frame is drawn from the same box fields.
half(0x9a7dd8,'movk',0x442c,0x4441)                                          # width 688 -> 772
rep(0x9a7dcc,'mov x10, #0x42e4000000000000','movz x10, #0x42fc, lsl #48')    # height 114 -> 126
rep(0x9a7df0,'mov x10, #0x41c0000000000000','movz x10, #0x4180, lsl #48')    # text 16 px below the top (was 24)
rep(0x9a7e20,'mov w8, #0x40c00000','movz w8, #0x4000, lsl #16')              # 2 px between the lines (was 6)
rep(0x9a7e3c,'mov w8, #2','mov w8, #3')                                      # three lines (was two)
# 22 DQH2 name plate of the battle balloon (0xabf3d4, only caller 0x9ab450) as on the PS4 (0xb1f680, 0xb1f944-0xb1fa5a): the plate was always 288 px wide.
#    PS4: the name is measured at 36 px; from 250 px on the plate is that width + 48 and the name is centred at half the plate + 14 (else 288 and 156).
_np=(cur+15)&~15   # build 36: in the 0x8c1088 area (the name form routine no longer leaves room behind it)
_a=asm("""    stp x29,x30,[sp,#-0x20]!
    movz w8,#0x4210,lsl #16
    stp w8,w8,[sp,#0x10]
    str xzr,[sp,#0x18]
    adrp x0,#0x183a000
    ldr x0,[x0,#8]
    ldr x0,[x0]
    mov x1,x20
    add x2,sp,#0x10
    add x3,sp,#0x18
    mov w4,#1
    fmov s0,wzr
    movz w8,#0x44f0,lsl #16
    fmov s1,w8
    bl #0x8b5e4c
    ldr s0,[sp,#0x18]
    movz w8,#0x437a,lsl #16
    fmov s1,w8
    fcmp s0,s1
    b.ge wide
    movz w8,#0x4390,lsl #16
    fmov s0,w8
    b out
wide:
    movz w8,#0x4240,lsl #16
    fmov s1,w8
    fadd s0,s0,s1
out:
    ldp x29,x30,[sp],#0x20
    ret""",_np)
_nq=_np+len(_a)
_b=asm("""    fadd s0,s1,s3
    ldr s2,[sp,#8]
    movz w8,#0x4390,lsl #16
    fmov s4,w8
    fcmp s2,s4
    b.eq out
    fmov s0,#0.5
    fmul s0,s2,s0
    fmov s4,#14.0
    fadd s0,s0,s4
out:
    ret""",_nq)
assert _nq+len(_b)<=CE,'no room for the name plate'
P[_np]=_a+_b; cur=_nq+len(_b)
rep(0xabf714,'ldr s0, [x8, #0xc34]',f'bl #{_np}'); rep(0xabf7c0,'fadd s0, s1, s3',f'bl #{_nq}')
# 23 (removed, see 31) online name entry window: used to look for the letter memory of the hero screen
FIX={}; REL=relocate(base)   # once: it uses up cave space
_p=cur
# 24 To Do line on the adventure log page (0x8dc0b0): the text call is a tail jump (0x8dc738), so the return address table cannot see it, and the Switch passes
#    width 0 = no limit. PS4 0x8dac46 passes 600 px: a longer text is narrowed to one line of 600 px. Before, 65 letters ran off the page on the right.
_t=asm("""    movz w8,#0x4416,lsl #16
    fmov s0,w8
    b #0x8af9dc""",_p); assert _p+len(_t)<=CE,'no room'
P[_p]=_t; rep(0x8dc738,'b #0x8af9dc',f'b #{_p}'); _p+=len(_t); cur=_p
# 25 PS4 width limits: 41 text calls pass width 0 (= no limit) or a narrower/wider limit than the PS4 English version. The instruction that sets s0 now loads -k
#    (fmov s0,#-k); the builder entry goes through _LIM, which turns -k into the PS4 width. No original call passes a negative whole width.
#    One call (0xad33d8, PS4 0xb379e4) has a width that depends on the box: size - 88 - 24.
_LS={0x8c6178:360,0x8c63fc:360,0x8c6500:360,0x8c65f0:360,0x8c66dc:360,0x8c67c4:360,   # PS4 0x8bfb7b 0x8c0119 0x8c0704 0x8c0d57
 0x8ce8dc:270,0x8ceecc:270,0x8cde30:270,0x8d2b34:270,0x8d36fc:270,0x8d4258:352,       # 0x8c9e39 0x8ca408 0x8c8fc5 0x8cf2c6 0x8cff21 0x8d09a1
 0x8d2070:350,0x8d2280:350,0x8d2474:350,0x8d2610:350,0x8dcb94:160,0x8df334:384,       # 0x8cde43 0x8ce335 0x8ce7fa 0x8cec1b 0x8daf58 0x8e11f0
 0x8ea488:240,0x8f058c:356,0x8f0678:356,0x8f07f8:356,0x8f13c8:240,0x8f14f4:140,       # 0x8eeb8b 0x8f3765 0x8f3883 0x8f39a5 0x8f4730 0x8f4874
 0x92603c:380,0x92656c:534,0x926c1c:300,0x9783b0:550,0xa185e8:336,0xa19b94:270,0xa1a23c:270,   # 0x93ac52 0x93b13f 0x93b7f1 0x99d941 0xa4d178 0xa4ed1b 0xa4f25a
 0xac1120:546,0xad6dfc:222,                                                           # 0xb21def 0xb3ad38
 0x8c8470:310,0x95d064:310,0x96292c:310,0x9b6388:250,0x9b66fc:400,0x9674bc:300,0x9689b8:300,0x95c9d0:15552} # other value on PS4: 0x8c32ea 0x9792e9 0x97f99c 0x9e3326 0x9e3590 0x985962 0x987604 0x978b84
_LV=sorted(set(_LS.values())); assert len(_LV)<=31
_LIM=0x14d680; _LE=0x14d98c   # old body of DQH1's print function 0x14d3d0 (section 16). Builds 34 and 35 (test_27a, v1.23) used 0x462764 by mistake: that is the
#    second half of the small function 0x46274c, which DQH1 calls once per battle (0x45fe7c)
_t=asm(f"""    fcmp s0,#0.0
    b.pl lout
    fcvtzs w9,s0
    neg w9,w9
    sub w10,w9,#1
    cmp w10,#{len(_LV)}
    b.hs lout
    adr x9,ltab
    ldrh w9,[x9,w10,uxtw #1]
    ucvtf s0,w9
lout:
    b #{SYM["entry_builder"]}
ltab:
    nop""",_LIM)[:-4]
_t+=b''.join(struct.pack('<H',v) for v in _LV); _t+=b'\0'*(-len(_t)%4)
_l2=_LIM+len(_t)
_t+=asm("""    ldr s0,[x20]
    movz w8,#0x42e0,lsl #16
    fmov s1,w8
    fsub s0,s0,s1
    fmov s1,wzr
    fmax s0,s0,s1
    ret""",_l2); assert _LIM+len(_t)<=_LE
P[_LIM]=_t; rep(0xad33b8,'fmov s0, wzr',f'bl #{_l2}')
for _a,_v in _LS.items():
    _i=ins(_a); assert _i.op_str.startswith(('s0, wzr','v0.16b, v','s0, [x8, #0x')),(hex(_a),_i.op_str); rep(_a,f'{_i.mnemonic} {_i.op_str}',f'fmov s0, #-{_LV.index(_v)+1}.0')
P[0x8af9dc]=asm(f'b #{_LIM}',0x8af9dc)   # was b #0x8c1088 (entry_builder)
# 26 name entry box of both games as on the PS4 (DQH1 PS4 0x2a4150, DQH2 PS4 0xaf7e00): wider box, no "*" for empty letters, the name drawn as one string at its
#    natural width, cursor line right behind it. Before: a 32 px grid for Japanese letters; the seventh letter slot (since v1.06) ran over the box edge.
DROP=set()   # shipped 4-byte records that lie in code replaced here
def blk26(a,end,src):
    new=asm(src,a); assert len(new)<=end-a,(hex(a),len(new),end-a); new+=asm('nop',0)*((end-a-len(new))//4); P[a]=new
    for x,b in REL[0]:
        if a<=x<end: assert x+len(b)<=end; DROP.add(x)
# DQH2 (0xaa7d0c; hero name and online name): box 352x80 at 782,552 (was 256x80 at 830), text at 816 (was 864)
rep(0xaa7d38,'movk x8, #0x4380, lsl #16','movk x8, #0x43b0, lsl #16')
rep(0xaa7d54,'movk x8, #0x444f, lsl #16','movk x8, #0x4443, lsl #16')
rep(0xaa7dcc,'add w8, w10, #0x480, lsl #12','add w8, w10, #0x3c0, lsl #12')
rep(0xaa7db0,'cbz w19, #0xaa7f20','nop')                 # an empty name goes to the builder too: it clears the letters
#    cursor behind the last letter; with ten letters under the tenth. 30 px wide.
blk26(0xaa7f18,0xaa8078,"""
    add x9,sp,#0x10
    mov x10,x22
    mov w11,#9
cl: ldrb w12,[x10],#1
    cbz w12,ce
    and w13,w12,#0xc0
    cmp w13,#0x80
    b.eq cs
    cbz w11,ce
    sub w11,w11,#1
cs: strb w12,[x9],#1
    b cl
ce: strb wzr,[x9]
    movz w8,#0x4200,lsl #16
    stp w8,w8,[sp,#0x40]
    str xzr,[sp,#0x48]
    ldr x0,[sp,#0x80]
    add x1,sp,#0x10
    add x2,sp,#0x40
    add x3,sp,#0x48
    mov w4,wzr
    fmov s0,wzr
    movz w8,#0x44f0,lsl #16
    fmov s1,w8
    bl #0x8b5e4c
    ldr s0,[sp,#0x48]
    movz w8,#0x444c,lsl #16
    fmov s1,w8
    fadd s0,s0,s1
    fmov s1,wzr
    fmov s2,#30.0
    ldr x11,[sp,#8]
    b #0xaa81a0""")
# DQH1 (0x2b6648): box 384x80 at 766,552 (was 256x80 at 830), text at 800 (was 864, one letter every 32 px), cursor 20 px wide behind the text
rep(0x2b66f4,'mov w8, #0x44870000','movz w8, #0x448f, lsl #16')
rep(0x2b6708,'add w16, w18, #0x3f8, lsl #12','add w16, w18, #0x2f8, lsl #12')
rep(0x2b6788,'add w25, w18, #0x480, lsl #12','add w25, w18, #0x380, lsl #12')
blk26(0x2b6810,0x2b68a4,"""
    mov w3,#10
    mov w4,#1
    mov x0,x22
    mov x1,x20
    mov x2,x21
    fmov s0,wzr
    fmov s1,wzr
    mov w5,wzr
    bl #0x158db4
    str xzr,[sp,#0x18]
    mov x0,x22
    mov x1,x21
    add x2,sp,#0x10
    add x3,sp,#0x18
    mov w4,wzr
    mov w5,#1
    mov w6,wzr
    fmov s0,wzr
    movz w8,#0x44f0,lsl #16
    fmov s1,w8
    bl #0x15dcb8
    ldr s0,[sp,#0x18]
    movz w8,#0x4448,lsl #16
    fmov s1,w8
    fmov s2,#20.0
    ldr x12,[sp,#8]
    mov w8,#0x8c00
    movz w10,#0x4419,lsl #16
    ldr w9,[x12,x8]""")
rep(0x2b68b4,'fadd s0, s0, s9','fadd s0, s0, s2')
# 27 DQH1 title menu window: the PS4 size (PS4 0x1acbb0: frame 448x178 at 148,116, rows 432 wide); takes the place of three records of the first releases
DROP|={0x1adb54,0x1adb70,0x1adb88}
rep(0x1adb54,'add w10, w9, #0x880, lsl #12','add w10, w9, #0xcc0, lsl #12')
rep(0x1adb70,'mov w9, #0x1c4','mov w9, #0x24c')
rep(0x1adb88,'mov w9, #0x43940000','movz w9, #0x43d8, lsl #16')
# 28 Accented letters, curly quotes, note and heart have their own one-byte codes in DQH1 text, 0xA1..0xDF, as on the PS4 (tools/fontpatch.py EXT). They count as
#    letters: width table of 192 entries (index = code - 0x20) instead of 96, drawn from the font row above the ASCII row (20 px cells, y 1984).
W1T=0x2b6c40; _w=__import__('json').load(open(os.environ['DQH_WIDTHS'] if 'DQH_WIDTHS' in os.environ else os.path.join(os.environ['DQH_WORK'],'build','ascii_widths.json')))
P[W1T]=struct.pack('<192f',*_w['dqh1'])                        # in the old cursor movement of the name entry (replaced below)
assert IMG[0xf43ee0:0xf43ee0+24]==struct.pack('<3Q',0x183c218,0x403,0x1013e78); P[0xf43ee0+16]=struct.pack('<Q',W1T)   # pointer to the width table
for a,r in ((0x159328,'w8'),(0x159680,'w9'),(0x15e2d4,'w13'),(0x15e3cc,'w13'),(0x168908,'w20'),(0x168a18,'w22'),(0x2b4360,'w17')): rep(a,f'cmp {r}, #0x5f',f'cmp {r}, #0xbf')
_A=[_LIM+len(P[_LIM])+15&~15,_LE]                 # rest of that body
def acave(src):
    b=asm(src,_A[0]); a=_A[0]; assert a+len(b)<=_A[1],('cave full',hex(a),len(b)); P[a]=b; _A[0]=a+len(b); return a
def uvfix(q,load,back):   # the quad was filled for index*20/2048 in the ASCII row; indices from 128 on belong to the row above
    return f"""    ldr s1,[{q},#0x18]
    fmov s2,#1.0
    fcmp s1,s2
    b.lt out
    fmov s2,#1.25
    fsub s1,s1,s2
    str s1,[{q},#0x18]
    ldr s1,[{q},#0x20]
    fsub s1,s1,s2
    str s1,[{q},#0x20]
    movz w9,#0x3f78,lsl #16
    str w9,[{q},#0x1c]
    movz w9,#0x3f7c,lsl #16
    str w9,[{q},#0x24]
out:
    {load}
    {back}"""
_u=acave(uvfix('x22','ldr s1,[x19,#0x20]','ret'))
rep(0x1595e8,'ldr s1, [x19, #0x20]',f'bl #{_u}'); rep(0x159858,'ldr s1, [x19, #0x20]',f'bl #{_u}')
#    ... typed names inside sentences (\eS0): 12 letters instead of 6 in the same memory: u16 letter indices at +0x94 / +0xac, one bit per letter "from the
#    letter table" at +0xc4 / +0xca (was: 6 words, 6 bytes). The letters get the full quad width like all other English letters.
def two(a,o1,o2,n1,n2='nop'): rep(a,o1,n1); rep(a+4,o2,n2)
two(0x159b58,'add x9, x19, w8, uxtw','add x9, x9, #0xc4','ldrh w9,[x19,#0xc4]'); two(0x159b74,'add x9, x19, w8, uxtw','add x9, x9, #0xca','ldrh w9,[x19,#0xca]')
two(0x159b7c,'ldrb w9, [x9]','cbz w9, #0x159bec','lsr w9,w9,w8','tbz w9,#0,#0x159bec')
rep(0x159bac,'add x8, x19, w8, uxtw #2','add x8,x19,w8,uxtw #1'); rep(0x159bc8,'add x8, x19, w8, uxtw #2','add x8,x19,w8,uxtw #1'); rep(0x159bd0,'ldr w8, [x8]','ldrh w8,[x8]')
two(0x159c4c,'add x10, x19, w8, uxtw','add x10, x10, #0xca','ldrh w10,[x19,#0xca]'); two(0x159c68,'add x10, x19, w8, uxtw','add x10, x10, #0xc4','ldrh w10,[x19,#0xc4]')
two(0x159c70,'ldrb w10, [x10]','cbz w10, #0x159ccc','lsr w10,w10,w8','tbz w10,#0,#0x159ccc')
rep(0x159c8c,'add x8, x19, w8, uxtw #2','add x8,x19,w8,uxtw #1'); rep(0x159ca8,'add x8, x19, w8, uxtw #2','add x8,x19,w8,uxtw #1'); rep(0x159cb0,'ldr w8, [x8]','ldrh w8,[x8]')
two(0x159e2c,'add x8, x19, w8, uxtw #2','ldr w8, [x8, #0x94]','add x8,x19,w8,uxtw #1','ldrh w8,[x8,#0x94]'); two(0x159e48,'add x8, x19, w8, uxtw #2','ldr w8, [x8, #0xac]','add x8,x19,w8,uxtw #1','ldrh w8,[x8,#0xac]')
#    measuring function
rep(0x15df94,'add x13, x14, x28','ldrh w13,[x20,#0xc4]'); two(0x15dfac,'add x13, x20, x28','add x13, x13, #0xca','ldrh w13,[x20,#0xca]')
rep(0x15dfb4,'ldrb w13, [x13]','lsr w13,w13,w28'); rep(0x15dfbc,'cbz w13, #0x15e01c','tbz w13,#0,#0x15e01c')
rep(0x15dff8,'add x13, x20, x28, lsl #2','add x13,x20,x28,lsl #1'); rep(0x15e000,'ldr w13, [x13]','ldrh w13,[x13]'); rep(0x15e024,'add x15, x15, #4','add x15,x15,#2')
two(0x15e054,'add x26, x20, x28','add x26, x26, #0xca','ldrh w26,[x20,#0xca]'); rep(0x15e06c,'add x26, x14, x28','ldrh w26,[x20,#0xc4]')
rep(0x15e070,'ldrb w26, [x26]','lsr w26,w26,w28'); rep(0x15e078,'cbz w26, #0x15e0dc','tbz w26,#0,#0x15e0dc')
rep(0x15e0b4,'add x15, x20, x28, lsl #2','add x15,x20,x28,lsl #1'); rep(0x15e0bc,'ldr w15, [x15]','ldrh w15,[x15]'); rep(0x15e0e4,'add x2, x2, #4','add x2,x2,#2')
two(0x15e140,'add x13, x20, w13, uxtw #2','ldr w13, [x13, #0x94]','add x13,x20,w13,uxtw #1','ldrh w13,[x13,#0x94]'); two(0x15e158,'add x13, x20, w13, uxtw #2','ldr w13, [x13, #0xac]','add x13,x20,w13,uxtw #1','ldrh w13,[x13,#0xac]')
#    second measuring function (0x168824)
rep(0x168c30,'add x25, x11, x23','ldrh w25,[x0,#0xc4]'); two(0x168c48,'add x25, x0, x23','add x25, x25, #0xca','ldrh w25,[x0,#0xca]')
rep(0x168c50,'ldrb w25, [x25]','lsr w25,w25,w23'); rep(0x168c58,'cbz w25, #0x168cb0','tbz w25,#0,#0x168cb0')
rep(0x168c94,'add x25, x0, x23, lsl #2','add x25,x0,x23,lsl #1'); rep(0x168c9c,'ldr w25, [x25]','ldrh w25,[x25]'); rep(0x168cb8,'add x24, x24, #4','add x24,x24,#2')
two(0x168ce8,'add x27, x0, x23','add x27, x27, #0xca','ldrh w27,[x0,#0xca]'); rep(0x168d00,'add x27, x11, x23','ldrh w27,[x0,#0xc4]')
rep(0x168d04,'ldrb w27, [x27]','lsr w27,w27,w23'); rep(0x168d0c,'cbz w27, #0x168d68','tbz w27,#0,#0x168d68')
rep(0x168d48,'add x26, x0, x23, lsl #2','add x26,x0,x23,lsl #1'); rep(0x168d50,'ldr w26, [x26]','ldrh w26,[x26]'); rep(0x168d70,'add x25, x25, #4','add x25,x25,#2')
two(0x168dcc,'add x21, x0, w22, uxtw #2','ldr w21, [x21, #0x94]','add x21,x0,w22,uxtw #1','ldrh w21,[x21,#0x94]'); two(0x168de4,'add x21, x0, w22, uxtw #2','ldr w21, [x21, #0xac]','add x21,x0,w22,uxtw #1','ldrh w21,[x21,#0xac]')
#    drawing one letter (0x1a6890)
two(0x1a6950,'add x11, x0, w10, uxtw #2','ldr w12, [x11, #0x94]','add x11,x0,w10,uxtw #1','ldrh w12,[x11,#0x94]'); two(0x1a698c,'add x11, x0, w10, uxtw #2','ldr w12, [x11, #0xac]','add x11,x0,w10,uxtw #1','ldrh w12,[x11,#0xac]')
two(0x1a69dc,'add x8, x0, w10, uxtw','add x8, x8, #0xc4','ldrh w8,[x0,#0xc4]'); two(0x1a69f4,'add x8, x0, w10, uxtw','add x8, x8, #0xca','ldrh w8,[x0,#0xca]')
two(0x1a69fc,'ldrb w8, [x8]','cbz w8, #0x1a6a60','lsr w8,w8,w10','tbz w8,#0,#0x1a6a60')
_v=acave(uvfix('x1',"""ldp s0,s1,[x0]
    ldr s2,[x0,#0x10]
    ldr s3,[x0,#0x1c]
    fadd s0,s0,s2""",'b #0x1a6ab8'))
rep(0x1a6a5c,'b #0x1a6ab4',f'b #{_v}')
#    fill in both names (0x1a64bc): original code for wide letters, new layout
blk26(0x1a64bc,0x1a6710,"""
    str x21,[sp,#-0x30]!
    stp x20,x19,[sp,#0x10]
    stp x29,x30,[sp,#0x20]
    add x29,sp,#0x20
    mov x19,x0
    strb w1,[x19,#0xd0]
    mov w0,wzr
    add x20,x19,#0x94
    add x21,x19,#0xc4
    bl one
    str w8,[x19,#0x8c]
    mov w0,#0xb
    add x20,x19,#0xac
    add x21,x19,#0xca
    bl one
    str w8,[x19,#0x90]
    ldp x29,x30,[sp,#0x20]
    ldp x20,x19,[sp,#0x10]
    ldr x21,[sp],#0x30
    ret
one:
    str x30,[sp,#-0x10]!
    bl #0x336c0
    adrp x12,#0x1836000
    ldr x12,[x12,#0x388]
    mov w8,wzr
    mov w9,wzr
next:
    ldrb w17,[x0],#1
    cbz w17,done
    sub w18,w17,#0x20
    cmp w17,#0x20
    b.lo ctl
    cmp w17,#0x80
    b.lo asc
    cmp w17,#0xa0
    b.lo wide
    cmp w17,#0xe0
    b.lo asc
wide:
    ldrb w18,[x0]
    cbz w18,done
    add x0,x0,#1
    orr w17,w18,w17,lsl #8
    mov w18,wzr
    mov w1,#0x803
srch:
    add w2,w18,w1
    lsr w2,w2,#1
    ldrh w3,[x12,w2,uxtw #1]
    cmp w17,w3
    b.eq found
    b.hi up
    sub w1,w2,#1
    b more
up:
    add w18,w2,#1
more:
    cmp w18,w1
    b.ls srch
    ldrh w18,[x19,#0x8a]
    b store
found:
    mov w18,w2
    b store
ctl:
    mov w18,#0xa
asc:
    mov w1,#1
    lsl w1,w1,w8
    orr w9,w9,w1
store:
    strh w18,[x20,w8,uxtw #1]
    add w8,w8,#1
    cmp w8,#12
    b.lo next
done:
    strh w9,[x21]
    ldr x30,[sp],#0x10
    ret""")
#    word wrap in the two engine functions (tools/dqh1_wrap.py): the new codes are letters of a word
import re as _re
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); import dqh1_wrap as _dw
def _ext(s,lp,rg):
    n=s.replace(f"    cmp {rg},#0x7f\n    b.hi {lp}orig\n    b.eq {lp}orig\n",f"    cmp {rg},#0xdf\n    b.hi {lp}orig\n    cmp {rg},#0x7f\n    b.lo {lp}letter\n    cmp {rg},#0xa0\n    b.lo {lp}orig\n{lp}letter:\n")
    assert n!=s; m=n.replace(f"    cmp w13,#0x5e\n    b.hi {lp}done\n",f"    cmp w13,#0x5e\n    b.lo {lp}ok\n    cmp w13,#0x7f\n    b.lo {lp}done\n    cmp w13,#0xbe\n    b.hi {lp}done\n{lp}ok:\n"); assert m!=n; return m
rep(0x15e1b4,IMG and f'{ins(0x15e1b4).mnemonic} {ins(0x15e1b4).op_str}',f'b #{acave(_ext(_dw.MEASURE,"m_","w28"))}'); rep(0x1591c0,f'{ins(0x1591c0).mnemonic} {ins(0x1591c0).op_str}',f'b #{acave(_ext(_dw.BUILD,"b_","w8"))}')
DROP|={0x15e1b4,0x1591c0}
# 29 Accented letters and curly quotes in DQH2 text (real UTF-8 characters): cells of their own in an empty row of the font (row 33). The glyph lookup 0x90726c
#    returns those cells and leaves the letter's own advance, which takes the place of the fixed advance of wide letters (36). Code: port of tools/ps4kb.
KB=os.environ.get('DQH_KB','/tmp/kb')
SK={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output(['llvm-nm',KB+'/kb.elf']).decode().splitlines()}
for _n,_a,_e in (('rd',0x2b6f40,0x2b700c),('rc',0x14d5c0,0x14d680),('rp',0xaa7198,0xaa7354),('r1',0xaa7454,0xaa76d4),('r2',0xaa76d4,0xaa78a4)):
    _b=open(f'{KB}/{_n}.bin','rb').read(); assert len(_b)<=_e-_a,_n; P[_a]=_b
    for x,b in REL[0]:
        if _a<=x<_e: DROP.add(x)
_K=[0xaa76d4+len(P[0xaa76d4]),0xaa78a4]
def kcave(src):
    a=_K[0]; b=asm(src,a); assert a+len(b)<=_K[1],('no room',hex(a),len(b)); P[a]=b; _K[0]=a+len(b); return a
rep(0x90726c,'mov w9, #0x20000',f'b #{SK["glyph"]}')
rep(0x8b0020,'mov w9, #0x41400000',f'bl #{SK["getgw"]}'); rep(0x8b0024,'add w24, w9, #0xd00, lsl #12','mov w24,w9')
rep(0x8b06a0,'mov w8, #0x41400000','mov x20,x0'); rep(0x8b06a4,'mov x20, x0',f'bl #{SK["getgw"]}'); rep(0x8b06a8,'add w9, w8, #0xd00, lsl #12','nop')
rep(0x8b6358,'add w8, w26, #0xd00, lsl #12',f'bl #{SK["getgw8"]}'); rep(0x8b64e8,'add w8, w26, #0xd00, lsl #12',f'bl #{SK["getgw8"]}'); rep(0x907900,'add w8, w25, #0xd00, lsl #12',f'bl #{SK["getgw8"]}')
#    the ASCII row of the font has all its real symbols again: letter widths of DQH2
_x=[(a,b) for a,b in REL[0] if 0x1043ed8<=a<0x1043ed8+384]; DROP|={a for a,b in _x}; assert all(a+len(b)<=0x1043ed8+384 for a,b in _x); P[0x1043ed8]=struct.pack('<96f',*_w['dqh2'][:96])
#    word wrap of the engine (tools/dqh2_wrap.py): these letters belong to the word
import dqh2_wrap as _dv
_FB=struct.unpack('<I',struct.pack('<f',36/32*float(os.environ.get('DQH_FSCALE','0.8'))))[0]   # extra letters: PS4 advance x 36/32 x letter scale (0.9 at 0.8)
_s=_dv.SRC.replace("    b.hi wend\n","    b.hi hi8\n",1).replace("wend:\n","""hi8:
    cmp w11,#0xc2
    b.lo wend
    sub sp,sp,#0x80
    stp x0,x1,[sp]
    stp x2,x3,[sp,#0x10]
    stp x4,x5,[sp,#0x20]
    stp x6,x7,[sp,#0x30]
    stp x8,x9,[sp,#0x40]
    stp x10,x14,[sp,#0x50]
    stp x15,x16,[sp,#0x60]
    stp x17,x30,[sp,#0x70]
    sub x0,x10,#1
    bl #%d
    mov w12,w0
    ldp x17,x30,[sp,#0x70]
    ldp x15,x16,[sp,#0x60]
    ldp x10,x14,[sp,#0x50]
    ldp x8,x9,[sp,#0x40]
    ldp x6,x7,[sp,#0x30]
    ldp x4,x5,[sp,#0x20]
    ldp x2,x3,[sp,#0x10]
    ldp x0,x1,[sp]
    add sp,sp,#0x80
    cbz w12,wend
    and w11,w12,#3
    add x10,x10,w11,uxtw
    sub x10,x10,#1
    lsr w12,w12,#2
    movz w11,#%d
    movk w11,#%d,lsl #16
    fmov s19,w11
    ucvtf s18,w12
    fmul s18,s18,s19
    adrp x13,#0x1837000
    ldr x13,[x13,#0x8a8]
    fmul s18,s18,s16
    fadd s17,s17,s18
    add w8,w8,#1
    b wloop
wend:
"""%(SK['xwid'],_FB&0xffff,_FB>>16),1); assert _s.count('hi8')==2
_t=asm(_s,0xc6df6c); assert len(_t)<=0xc6e208-0xc6df6c; P[0xc6df6c]=_t; rep(0x8b0084,f'{ins(0x8b0084).mnemonic} {ins(0x8b0084).op_str}','b #0xc6df6c')

#    texts inside the program that the older patch wrote with the old font cells (` ^ { | ...); the launcher (below 0x17a4000) keeps those cells
_old={96:'‘',94:'’',123:'é',124:'ü',125:'â',126:'ø',64:'Ü',36:'è',61:'ñ',95:'ê',92:'à'}; _n=0
import textbuild as _tb
for a,b in REL[0]:
    if 0x17a4000<=a<0x1838000 and len(b)>8 and any(c in _old for c in b) and all(c>=32 or c in(0,10,27) for c in b):
        _z=b.rstrip(b'\0'); _u=_tb.to_game(''.join(_old.get(c,chr(c)) for c in _z),'cp932' if a<0x17d0000 else 'utf-8')
        _e=a+len(b)
        while IMG[_e]==0: _e+=1
        assert a+len(_u)<_e,('no room',hex(a),len(_u),_e-a); DROP.add(a); P[a]=_u+b'\0'*max(1,len(b)-len(_u)); _n+=1; print('text',hex(a),_u)
assert _n==6,_n

# 30 The keys of the PS4 keyboard: blocks 0-3 (A-Z, capitals with accents, a-z, small letters with accents: 30 keys each) and the side keys (back, OK).
#    The key tables of the two Japanese pages (120 pointers each) lie behind each other, so the 122 keys fill the first page and two places of the second.
_PK=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ps4_keys.json'),encoding='utf-8'))
from textbuild import to_game as _tg
def _rela():
    a=b=0xf43ee0; ok=lambda k: struct.unpack_from('<Q',IMG,k+8)[0]&0xffffffff in(0x403,0x101,0x401,0x402) and struct.unpack_from('<Q',IMG,k)[0]<0x2540000
    while ok(a-24): a-=24
    while ok(b): b+=24
    return a,b
_ra,_rb=_rela(); _slot={struct.unpack_from('<Q',IMG,k)[0]:k for k in range(_ra,_rb,24)}
_busy=set()                                                        # rodata changed by the older patch: not used as a source of strings
for a,b in REL[0]:
    if a>=0xdc3000 and not _ra<=a<_rb: _busy.update(range(a,a+len(b)))
for a,b in P.items():
    if a>=0xdc3000: _busy.update(range(a,a+len(b)))
_free=[0x1013bc8,0x1013c6f]; _sc={}
for a,b in REL[0]:
    if _free[0]<=a<_free[1]: DROP.add(a)
_ks=set()
def _str(b):
    if b in _sc: return _sc[b]
    i=0xdc3000
    while 1:
        i=IMG.find(b+b'\0',i,0x17a0285)
        if i<0 or not any(k in _busy or _ra<=k<_rb for k in range(i,i+len(b)+1)) and not 0x1013bc8-4<=i<0x1013c6f: break
        i+=1
    if i<0: i=_free[0]; _free[0]+=len(b)+1; assert _free[0]<=_free[1],'no room for the key strings'; P[i]=b+b'\0'
    _sc[b]=i; return i
for _g,_t,_enc in (('dqh1',0x17b67c0,'cp932'),('dqh2',0x180c7c8,'utf-8')):
    _keys=[c for r in _PK[_g] for c in r]+_PK['side']; assert len(_keys)==122 and all(len(r)==5 for r in _PK[_g])
    _own=[_t+8*i for i in range(240)]; _spare=[_slot[x] for x in _own[122:] if x in _slot]
    for x in _own:
        if x in _slot:
            for a,b in REL[0]:
                if _slot[x]<=a<_slot[x]+24: DROP.add(a)
    for i,c in enumerate(_keys):
        b=c.encode(_enc) if c=='←' else _tg(c,_enc); s=_str(b); x=_own[i]
        if x in _slot: P[_slot[x]+16]=struct.pack('<Q',s)
        else: k=_spare.pop(); assert struct.unpack_from('<Q',IMG,k+8)[0]==0x403; P[k]=struct.pack('<QQQ',x,0x403,s)

# 31 Name entry windows with the PS4 keyboard (tools/ps4kb): window sizes, places of the keys, cursor, ten letters.
def ship(a,new):                                                    # replaces an instruction that the older patch had changed
    n=[x for x,b in REL[0] if x<=a<x+len(b)]; assert all(x==a for x in n),hex(a)
    DROP.update(n); assert a not in P; P[a]=asm(new,a) if new else IMG[a:a+4]
#  DQH1 window (PS4 0x2a4150): 1208 x 392 at 356,636; blocks at x 40,304,568,832,1096, y 88, keys 48 x 48
rep(0x2abe14,'mov w9, #0x43f40000','movz w9,#0x43b2,lsl #16'); rep(0x2abe18,'add w10, w9, #0x2b0, lsl #12','add w10,w9,#0x6d0,lsl #12')
rep(0x2abe28,'mov w10, #0x44b30000','movz w10,#0x44c3,lsl #16'); rep(0x2abe2c,'stp w10, w11, [x19, #0x30]',f"bl #{acave('movk w10,#0x8000; stp w10,w11,[x19,#0x30]; ret'.replace('; ',chr(10)))}")
rep(0x2abed8,'add w8, w9, #0x3b0, lsl #12','add w8,w9,#0x7d0,lsl #12')
rep(0x2abf24,'adrp x8, #0x100c000','movz w8,#0x43b2,lsl #16'); rep(0x2abf28,'ldr s8, [x8, #0xe34]','fmov s8,w8')
blk26(0x2b6304,0x2b64b4,"""
    movz x20,#0
lp: movz w8,#264
    mul w8,w20,w8
    add w8,w8,#40
    scvtf s0,w8
    fadd s0,s9,s0
    movz w8,#0x42b0,lsl #16
    fmov s1,w8
    fadd s1,s8,s1
    adrp x1,#0x17b6000
    add x1,x1,#0x7c0
    movz w8,#0xf0
    madd x1,x20,x8,x1
    movz w8,#0x870
    movz w9,#0x1e48
    madd x3,x20,x8,x19
    add x3,x3,x9
    cmp x20,#4
    mov w2,#30
    mov w4,#5
    b.ne go
    mov w2,#2
    mov w4,#1
go: bl #0x2b6918
    add x20,x20,#1
    cmp x20,#5
    b.ne lp""")
rep(0x2b6518,'cmp w8, #3','cmp w8,#4')
blk26(0x2ac048,0x2ac2b8,"""
    ldrb w9,[x21]
    cbnz w9,out
    ldr w9,[x23]
    cmp w9,#0x3fe
    b.gt out
    ldr x10,[x20,#0x6098]
    movz w8,#0x1e48
    add x8,x19,x8
    str x8,[x10]
    movz w9,#0x22e0
    add x8,x8,x9
    str x8,[x10,#8]
    ldr w9,[x24]
    cmp w9,#7
    csinv w9,w9,wzr,lo
    str w9,[x10,#0x10]
    add x9,x10,#0x18
    str x9,[x20,#0x6098]
    ldr w9,[x23]
    add w9,w9,#1
    str w9,[x23]
    str xzr,[x10,#0x18]
out:
    b #0x2ac2b8""")
ship(0x2ac480,'mov w11,#0x4128'); ship(0x2ac4f4,'cmp x8,#0x2d0'); ship(0x2b6768,'mov w14,#0x4128')
rep(0x2b6a8c,'cmp w10, #3','cmp w10,#4'); ship(0x2b6b34,'cmp w8,#9'); rep(0x2b6b3c,'mov w8, #3','mov w8,#4'); rep(0x2b6b48,'mov w9, #2','mov w9,#1')
rep(0x2b6b68,'cmp w8, #2','cmp w8,#1'); rep(0x2b6b70,'cmp w8, #1','cmp w8,#0')
rep(0x2b619c,'mov w9, #3','mov w9,#4'); rep(0x2b61a8,'mov w8, #2','mov w8,#1'); rep(0x2b6180,'b #0x2b6c40',f'b #{SK["move1"]}')
ship(0x2ad158,f"b #{acave('cmp x0,#9; mov w8,#9; csel w8,w0,w8,lo; b #0x2ad15c'.replace('; ',chr(10)))}")            # place of the next letter when the window opens
rep(0x2aa878,'mov w8, #5','mov w8,#9'); rep(0x2aa87c,'cmp x0, #0xb','cmp x0,#9'); rep(0x2aa880,'lsr x9, x0, #1','mov x9,x0')
#  DQH2 window (hero, cousin and online name; PS4 0xaf7e00): size as before, blocks at x 40,236,432,628,824, keys 36 x 48. The letters of the keys live in the storage
#  of dqh2_ps4text (one keyboard is open at a time); the window's own letter arrays now hold heading (40) and name (10), so the online window no longer needs the
#  hero screen's extra memory (crash in test_26a).
for a in [x for x,b in REL[0] if 0xaa6d80<=x<0xaa6e58]: ship(a,None)                                    # constructor: original
rep(0xaa7948,'mov w3, #0x14','mov w3,#0x28'); DROP.add(0xaa7a80); rep(0xaa7a80,f'{ins(0xaa7a80).mnemonic} {ins(0xaa7a80).op_str}','mov w8,#0x540')
blk26(0xaa7a8c,0xaa7ba0,f"""
    bl #{SYM['kbpool']}
    cbz x0,out
    mov x20,x0
    movz x21,#0
lp: movz w8,#196
    mul w8,w21,w8
    add w8,w8,#40
    scvtf s0,w8
    fadd s0,s9,s0
    movz w8,#0x42b0,lsl #16
    fmov s1,w8
    fadd s1,s8,s1
    stp s0,s1,[sp,#0x28]
    add x0,sp,#0x28
    adrp x1,#0x180c000
    add x1,x1,#0x7c8
    movz w8,#0xf0
    madd x1,x21,x8,x1
    movz w8,#0x870
    madd x3,x21,x8,x20
    cmp x21,#4
    mov w2,#30
    mov w4,#30
    mov w5,#5
    b.ne go
    mov w2,#2
    mov w4,#4
    mov w5,#1
go: bl #0xaa820c
    add x21,x21,#1
    cmp x21,#5
    b.ne lp
out:""")
rep(0xaa8434,'fmul s0, s0, s10',f"bl #{kcave('movz w10,#0x4210,lsl #16; fmov s1,w10; fmul s0,s0,s1; ret'.replace('; ',chr(10)))}")
rep(0xaa7be8,'movk x8, #0x4240, lsl #16','movk x8,#0x4210,lsl #16'); rep(0xaa7c00,'cmp w8, #3','cmp w8,#4')
blk26(0xaa7c10,0xaa7cb4,"""
    adrp x20,#0x192b000
    add x20,x20,#0x520
    ldr w11,[x19,#0x236c]
    ldr w10,[x19,#0x2368]
    ldr w9,[x19,#0x2364]
    mov w12,#36
    mul w10,w10,w12
    mov w12,#196
    madd w10,w11,w12,w10
    add w10,w10,#32
    scvtf s0,w10
    fadd s0,s0,s9
    mov w12,#48
    mul w9,w9,w12
    add w9,w9,#80
    scvtf s1,w9
    fadd s1,s1,s8""")
ship(0xaa7e34,'mov w3,#10'); ship(0xaa7f0c,'mov w8,#0x270'); ship(0xaa7f10,None)
rep(0xaa714c,'b #0xaa7454',f'b #{SK["move2"]}'); assert SK['push2']==0xaa7198; rep(0xaa7154,'mov w8, #3','mov w8,#4'); rep(0xaa7160,'mov w8, #2','mov w8,#1')
for a,r in((0xaa7408,'cmp w0,#9'),(0xaa7410,'mov w0,#9'),(0xaa05c0,'cmp w0,#9'),(0xaa05c8,'mov w0,#9')): ship(a,r)
blk26(0xa75888,0xa75a50,f"""
    adrp x15,#{0x253e000}
    ldr x15,[x15,#0x800]
    cbz x15,out
    ldr w12,[x11]
    cmp w12,#0x7fe
    b.gt out
    mov w13,#0xc0a8
    ldr x14,[x9,x13]
    str x15,[x14]
    movz w12,#{123*0x48}
    add x15,x15,x12
    str x15,[x14,#8]
    mov w15,#0xc0d0
    ldr w15,[x9,x15]
    cmp w15,#6
    csinv w15,w15,wzr,lo
    str w15,[x14,#0x10]
    add x15,x14,#0x18
    str x15,[x9,x13]
    str xzr,[x14,#0x18]
    ldp w13,w14,[x11]
    add w13,w13,#1
    add w14,w14,w12
    stp w13,w14,[x11]
out:
    b #0xa75a50""")
rep(0xa75ac4,'mov w12, #0x1d28','mov w12,#0x540'); ship(0xa75ad8,None); rep(0xa75c48,'mov w14, #0x1b78','mov w14,#0x270'); ship(0xa75c50,None); ship(0xa75cbc,'cmp x10,#0x2d0')
# 27 (28 Dec 2026, after the test of 100% letters) places where the PS4 differs, read from both programs
#    DQH1 help box of Camera Settings (0x1d2128 = PS4 0x1c3a80) and of the same page in the pause menu (0x201564 = PS4 0x1ea200): x 64 -> 36, 720 -> 768 px
rep(0x1d2524,'add w10, w22, #0x800, lsl #12','add w10,w22,#0x100,lsl #12'); rep(0x1d2534,'add w10, w20, #0x9c0, lsl #12','add w10,w20,#0xa80,lsl #12')
rep(0x201920,'sub w8, w22, #0x700, lsl #12','sub w8,w22,#0xe00,lsl #12'); rep(0x201934,'add w8, w24, #0x980, lsl #12','add w8,w24,#0xa40,lsl #12')
#    DQH1 Hero / Friend plates of the confirm page (0x2acd34 = PS4 0x2be4d0): plate 516 -> 616 px, left edge +14 -> -36, label centre 172 -> 122
rep(0x2acd70,'ldr s0, [x9, #0xca4]','ldr s0,[x9,#0xf8c]'); rep(0x2acd7c,'ldr s1, [x9, #0x2d8]','fmov s1,wzr')
rep(0x2ace18,'ldr s1, [x8, #0xcb4]','ldr s1,[x8,#0xd9c]'); rep(0x2ace78,'ldr s0, [x8, #0xd04]','ldr s0,[x8,#0xd24]')
#    DQH2 Hero / Cousin plates of the confirm page (0xad68a4 = PS4 0xb3a5d0): label centre 129 -> 99
rep(0xad6ab8,'ldr s0, [x8, #0x9c4]','ldr s0,[x8,#0x160]')
for _a,_v in ((0x100cf8c,-36.),(0x100cd9c,616.),(0x100cd24,122.),(0x103d160,99.)): assert struct.unpack_from('<f',IMG,_a)[0]==_v
#    DQH1 trophy descriptions: 28 px letters as on the PS4 (0x282f7b), measured and drawn; the other twelve windows are marked P() in tools/namefmt/wrap1.c.
#    Only with letters at 100% of the PS4 size.
if float(os.environ.get('DQH_FSCALE','0.8'))>=1: rep(0x296c70,'mov x8, #0x4200000000000000','mov x8,#0x41e0000000000000'); rep(0x296c74,'movk x8, #0x4200, lsl #16','movk x8,#0x41e0,lsl #16'); rep(0x296d8c,'mov w8, #0x42000000','mov w8,#0x41e00000')
#    width of the long dash and pauses \\eMU, \\eMV, \\eMW (tables in letters): PS4 DQH1 2, 3, 4 x 12 px of 32 (0x197d50, language not Japanese), Switch 2, 3, 4 letters;
#    PS4 DQH2 V 2, W 3, X 4 x 0.5 (0x8a9824), Switch without the 0.5. x the letter scale of the patch
_ds=float(os.environ.get('DQH_FSCALE','0.8'))
for _t,_o,_n in ((0x101ca7c+30*4,(2.,3.,4.),(.75,1.125,1.5)),(0x1048af0+31*4,(2.,3.,4.),(1.,1.5,2.))):
    assert struct.unpack_from('<%df'%len(_o),IMG,_t)==_o; assert _t not in P; P[_t]=struct.pack('<%df'%len(_n),*[x*_ds for x in _n])
#    Ruled lines under these descriptions: PS4 44, 88, 132 px (28 px letters + 16), trophies 36, 72; Switch 48, 96, 144 and 40, 80. The number is read from another constant.
if _ds>=1:
    for _l,_v,_c in ((0x178850,44,0x100cb44),(0x178994,44,0x100cb44),(0x178890,88,0x100cb38),(0x178a58,88,0x100cb38),(0x17dc70,44,0x100cb44),(0x17dda0,44,0x100cb44),(0x17dccc,88,0x100cb38),(0x17de5c,88,0x100cb38),
        (0x1b1360,44,0x100cb44),(0x1b13c0,88,0x100cb38),(0x1b1420,132,0x1002a18),(0x1bb4dc,44,0x100cb44),(0x1bb520,88,0x100cb38),(0x1bb630,44,0x100cb44),(0x1bb6f4,88,0x100cb38),(0x1bdc18,44,0x100cb44),(0x1bdc5c,88,0x100cb38),
        (0x1bdd6c,44,0x100cb44),(0x1bde30,88,0x100cb38),(0x1e6954,44,0x100cb44),(0x1e6998,88,0x100cb38),(0x1e6aa8,44,0x100cb44),(0x1e6b6c,88,0x100cb38),(0x1fa2fc,44,0x100cb44),(0x1fa380,88,0x100cb38),(0x1fa488,44,0x100cb44),
        (0x1fa57c,88,0x100cb38),(0x2969c4,36,0x10029a0),(0x296a20,72,0x1006a34),(0x296aec,36,0x10029a0),(0x296b90,72,0x1006a34)):
        assert struct.unpack_from('<f',IMG,_c)[0]==_v
        _i=ins(_l); _s,_r=re.match(r'(s\d+), \[(x\d+), #',_i.op_str).groups(); _a=_l-4
        while not (ins(_a).mnemonic=='adrp' and ins(_a).op_str.startswith(_r+',')): _a-=4
        assert struct.unpack_from('<f',IMG,int(ins(_a).op_str.split('#')[1],16)+int(_i.op_str.split('#')[1].rstrip(']'),16))[0] in {44:(48,),88:(96,),132:(144,),36:(40,),72:(80,)}[_v] and _l-_a<=12
        assert _l not in P and _a not in P; P[_a]=asm('adrp %s, #%d'%(_r,_c&~0xfff),_a); P[_l]=asm('ldr %s,[%s,#%d]'%(_s,_r,_c&0xfff),_l)
#    DQH1 name plate of dialogue and balloon (0x20b74c = PS4 0x2c43d0, plate 312 px): the PS4 squeezes the name to 160 px, the Switch passed the name's own width
assert struct.unpack_from('<f',IMG,0x100cb48)[0]==160
rep(0x20b8a0,'adrp x9, #0x100c000','ldr s5,[x8,#0xb48]'); rep(0x20b8d4,'ldr x8, [sp, #8]','ldr s2,[x8,#0xb2c]'); rep(0x20b8d8,'ldr s2, [x9, #0xb2c]','ldr x8,[sp,#8]'); rep(0x20b940,'ldr s0, [sp]','fmov s0,s5')
#    DQH1 save list (0x2b1084 = PS4 0x2be740): "Play Time" / "Recorded" 432 -> 492, their values 584 -> 644, the line between them 396 -> 456 (520 -> 460 wide), so a
#    ten-letter name does not reach the labels
for _a,_r,_o,_n,_v in ((0x2b1270,'s0',0xbec,0xfec,456),(0x2b1f74,'s2',0xc04,0xb6c,460),(0x2b1810,'s0',0xc98,0xd18,492)): rep(_a,'ldr %s, [x8, #%#x]'%(_r,_o),'ldr %s,[x8,#%#x]'%(_r,_n)); assert struct.unpack_from('<f',IMG,0x100c000+_n)[0]==_v
rep(0x2b1a84,'ldr s0, [x9, #0xc0c]','ldr s0,[x9,#0xf1c]'); assert struct.unpack_from('<f',IMG,0x100cf1c)[0]==644
#    the same for the Battle Records pages for weapons (0x182c70 = PS4 0x17bb40) and recipes (PS4 0x17eee0), whose ruled lines come from tables {x, y, width}
if _ds>=1:
    for _a,_o,_n in ((0x1013dc8,488.,484.),(0x1013dd4,536.,528.),(0x1013e04,408.,404.),(0x1013e10,456.,448.)):
        assert struct.unpack_from('<f',IMG,_a)[0]==_o and _a not in P; P[_a]=struct.pack('<f',_n)
# 32 heading of the list windows (DQH2 0x8b7734, 53 callers; DQH1 0x1637ec, 35 callers): the window has 16 letter slots (object + 0x248 .. 0x6c8) and stored the length of
#    the heading as the number of slots to draw, without a limit. From the 17th letter on the draw list ran into the fields behind the slots and the game stopped
#    (DQH2 manual, "Returning Characters"). The PS4 (0x8b2dc0) does the same with room for 144 letters. Here: at most 16 slots, the storage for extra letters (section 2 / 18)
#    draws the rest. The room for the two instructions comes from constants that were loaded twice / two stores joined.
rep(0x8b7b70,'str w0, [x19, #0x6c8]','cmp w0,#0x10'); rep(0x8b7b74,'mov w9, #0x20000','mov w3,#0x10'); rep(0x8b7b78,'movk w9, #0x7e54','csel w0,w0,w3,ls')
rep(0x8b7b7c,'mov w10, #0x19','str w0,[x19,#0x6c8]'); rep(0x8b7b80,'mov w3, #0x10','add w9,w8,#8'); rep(0x8b7ba0,'mov w8, #0x20000','add w8,w8,#4'); rep(0x8b7ba4,'movk w8, #0x7e50','mov w10,#0x19')
rep(0x163dc8,'str w0, [x19, #0x6c8]','cmp w0,#0x10'); rep(0x163dcc,'str s1, [x20, #0xc]','csel w0,w0,w3,ls'); rep(0x163dd0,'str s0, [x20, #8]','str w0,[x19,#0x6c8]')
rep(0x163ddc,'str s0, [x20, #0x58]','stp s0,s1,[x20,#8]'); rep(0x163de0,'str s1, [x20, #0x5c]','stp s0,s1,[x20,#0x58]')
# 33 DQH2 manual lists (sections 0x96e0a0, pages 0x96d470): the PS4 size (PS4 0x98ed0c / 0x98d9d9: frame 516 px, rows 128 .. 628 = 500 px; Switch 448 and 128 .. 560).
#    "Getting Fired Up/Evading Attacks" and "The Armourer and the Orb Seller" stood out of the frame.
rep(0x96d538,'mov w9, #0x43e00000','mov w9,#0x44010000'); rep(0x96d580,'mov w10, #0x230','mov w10,#0x274')
rep(0x96e0dc,'mov w12, #0x43e00000','mov w12,#0x44010000'); rep(0x96e0f8,'mov w12, #0x230','mov w12,#0x274')
_fin=None
def final():
    global _fin,REL
    if _fin: return _fin
    mine=set(); 
    for a,b in P.items():
        for k in range(len(b)): assert a+k not in mine,hex(a+k); mine.add(a+k)
    out=[]
    for a,b in REL[0]:
        if a in DROP: continue
        if a in FIX: assert len(b)==4; b=FIX[a]
        ov=[k for k in range(len(b)) if a+k in mine]
        if ov:
            assert a in (0x8b0758,0x8b09c0),('overlap with shipped record',hex(a),len(b)); continue
        out.append((a,b))
    out+=sorted(P.items()); seen=set()
    for a,b in out:
        if a>=0xdc3000: continue
        for k in range(a,a+len(b)): assert k not in seen,('two records',hex(k)); seen.add(k)
        assert not (a<0xdc3000 and a+len(b)>0xdc2430),('outside .text',hex(a))
    _fin=out; return out
def write(path):
    o=bytearray(b'IPS32')
    for a,b in final(): o+=struct.pack('>I',a+0x100)+struct.pack('>H',len(b))+b
    o+=b'EEOF'; assert b'EEOF' not in b''.join(struct.pack('>I',a+0x100) for a,b in final()); open(path,'wb').write(o); return len(o)
if __name__=='__main__':
    print('records',len(final()),'mine',len(P),'cave used',hex(cur),'of',hex(CE),'free',CE-cur); print(write('/tmp/w/port/internal_36.ips'))
