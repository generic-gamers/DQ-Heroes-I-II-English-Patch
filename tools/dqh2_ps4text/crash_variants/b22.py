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
code=open('/tmp/w/iso/port.bin','rb').read()
import subprocess
SYM={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output(['llvm-nm','/tmp/w/iso/port.elf']).decode().splitlines()}
P[CB]=code; cur=CB+len(code); cur=(cur+15)&~15
def cave(src):
    global cur
    b=asm(src,cur); a=cur; assert a+len(b)<=CE; P[a]=b; cur=a+len(b); return a
base=pickle.load(open('/tmp/w/base11a.pkl','rb'))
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
    cmp {ch},#0x7c          /* the patch font keeps u-umlaut at '|' and U-umlaut at '@' */
    b.ne plain
    mov {ch},#0x40
plain:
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
# 15 Equipment page row labels ("Accessories"): 8 letters are reserved and built, but only 6 were put on the draw list (all 603 text
# calls checked: the only place that draws fewer letters than it builds)
rep(0x9632dc,'add x11, x21, #0x1b0','add x11, x21, #0x240'); rep(0x96331c,'add w12, w12, #0x1b0','add w12, w12, #0x240')
# 16 storage for the extra letters: the last 2 MB of the process heap, set aside before the game's allocator gets the rest. Nothing is taken
# from the game's own heaps, so every allocation of the game (graphics memory included) stays where it is without the patch.
rep(0x80e0,'mov x1, x19','b #%d'%cave('''
    sub x1,x19,#0x200,lsl #12
    add x8,x0,x1
    adrp x9,#0x253e000
    str x8,[x9,#0x818]
    b #0x80e4'''))
# 17 2D rectangles are written to the vertex/index ring in 8 wide writes instead of 30 small ones (same bytes). The ring is graphics memory: in
# Eden every CPU write to it is tracked, so the many small writes cost 10-15 us per rectangle and, with more letters on screen, ended in a
# lost Vulkan device. Entry: w8 first free vertex, x19 context, x22 corners, x21 colours, x20 texture coordinates, s8 depth, x23 index count.
def repblk2(a,end,src):
    new=asm(src,a); assert len(new)<=end-a,(len(new),end-a); new+=asm('nop',0)*((end-a-len(new))//4); assert a not in P; P[a]=new
repblk2(0xbb6e44,0xbb6f34,'''
 ldr x9,[x19,#0x2918]
 mov w10,#0x18
 umaddl x8,w8,w10,x9
 ldr d0,[x22]
 ldr s1,[x21]
 zip1 v1.2s,v8.2s,v1.2s
 mov v0.d[1],v1.d[0]
 ldr d2,[x20]
 ldr d3,[x22,#0x10]
 mov v2.d[1],v3.d[0]
 ldr s4,[x21,#8]
 zip1 v4.2s,v8.2s,v4.2s
 ldr d5,[x20,#0x10]
 mov v4.d[1],v5.d[0]
 ldr d6,[x22,#0x18]
 ldr s7,[x21,#0xc]
 zip1 v7.2s,v8.2s,v7.2s
 mov v6.d[1],v7.d[0]
 ldr d16,[x20,#0x18]
 ldr d17,[x22,#8]
 mov v16.d[1],v17.d[0]
 ldr s18,[x21,#4]
 zip1 v18.2s,v8.2s,v18.2s
 ldr d19,[x20,#8]
 mov v18.d[1],v19.d[0]
 stp q0,q2,[x8]
 stp q4,q6,[x8,#0x20]
 stp q16,q18,[x8,#0x40]
 ldr x8,[x19,#0x2920]
 ldr w9,[x23]
 add x8,x8,x9,lsl #1
 ldr w9,[x19,#0x2950]
 mov x10,#0x0001000100010001
 mul x10,x9,x10
 movz x11,#1,lsl #16
 movk x11,#2,lsl #32
 add x10,x10,x11
 str x10,[x8]
 add w10,w9,w9,lsl #16
 movz w11,#2
 movk w11,#3,lsl #16
 add w10,w10,w11
 str w10,[x8,#8]
''')
# 14 the shipped caves sat in the zero padding after the code (0xdc2440..0xdc2fa4). Ryujinx loads only the exact size of .text, so
# they were missing there and the game crashed (jump to 0xdc2c00). They move into code that nothing calls: exported zlib helpers
# (inflateSetDictionary..inflateCopy, crc32_combine, adler32_combine) and the rest of the 0x8c1088 area.
def relocate(recs):
    global cur
    PAD=(0xdc2430,0xdc3000); DATA=range(0xdc2ca8,0xdc2d0c)
    caves=sorted([(a,b) for a,b in recs if PAD[0]<=a<PAD[1]],key=lambda r:-len(r[1]))
    cur=(cur+3)&~3; free=[[0xc6ca7c,0xc6d054],[0xc6df6c,0xc6e208],[0xc6db74,0xc6dc30],[cur,CE]]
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
_fin=None
def final():
    global _fin,REL
    if _fin: return _fin
    REL=relocate(base)
    mine=set(); 
    for a,b in P.items():
        for k in range(len(b)): assert a+k not in mine,hex(a+k); mine.add(a+k)
    out=[]
    for a,b in REL[0]:
        ov=[k for k in range(len(b)) if a+k in mine]
        if ov:
            assert a in (0x8b0758,0x8b09c0),('overlap with shipped record',hex(a)); continue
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
    print('records',len(final()),'mine',len(P),'cave used',hex(cur),'of',hex(CE),'free',CE-cur); print(write('/tmp/w/iso/cur.ips'))
