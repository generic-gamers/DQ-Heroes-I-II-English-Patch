# Whole name entry window of both games in the CPU emulator: layout, draw list, key pressing, deleting, OK, name fields.
import sys,struct,json; from emu import *; import build17,emu
from unicorn import *; from unicorn.arm64_const import *
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); from textbuild import to_game; from fontpatch import EXT
from t10 import E1,ST1
K=json.load(open('ps4_keys.json')); f=lambda mu,a,n=1: struct.unpack('<%df'%n,mu.mem_read(a,4*n)); q=lambda mu,a: struct.unpack('<Q',mu.mem_read(a,8))[0]; i=lambda mu,a: struct.unpack('<i',mu.mem_read(a,4))[0]
BASE=0x50000000; O=0x50010000; CTX=0x50300000; LST=0x50310000; err=[]
def ck(c,*m):
    if not c: err.append(m); print('WRONG',*m) if len(err)<15 else 0
def ret(uc,a,s,u): uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
def slen(uc,a,s,u): uc.reg_write(X[0],len(bytes(uc.mem_read(uc.reg_read(X[0]),0x400)).split(b'\0')[0])); ret(uc,a,s,u)
def cell1(u):
    r=round(u[1]*2048); c=round(u[0]*2048/20); return chr(32+c) if r==2016 else EXT.get(0xa0+c,'?') if r==1984 else '#'
def cell2(u):
    r=round(u[1]*2048); return chr(32+round(u[0]*4096/24)) if r==2012 else EXT.get(0xa0+round(u[0]*4096/36),'?') if r==33*36 else '#'
def keyscheck(g,D,x0,y0,dx,dy,step):
    want={}
    for b in range(4):
        for r in range(6):
            for c in range(5):
                k=K[g][b*6+r][c]
                if k!=' ': want[(x0+step*b+dx*c,y0+dy*r)]=k
    want[(x0+step*4,y0)]='#'; want[(x0+step*4,y0+dy)]='O'
    got={(round(a[0]),round(a[1])):s for a,s in D}
    for p,k in want.items(): ck(got.get(p)==k or k=='#',g,'key',k,p,got.get(p))
    ck(set(got)-set(want)<={(x0+step*4+z,y0+w) for z in range(1,40) for w in(0,dy)},g,'extra letters',[ (p,got[p]) for p in set(got)-set(want)][:6])
    return max(p[0] for p in got),max(p[1] for p in got)
# ---------------- DQH1
def dq1():
    e=E1(build17.final()); mu=e.mu; mu.mem_map(BASE,0x400000); e.st1(); mu.mem_write(q(mu,0x183f9f8),struct.pack('<Q',ST1)); mu.mem_write(q(mu,0x1839a68),b'\0'*8); mu.mem_write(q(mu,0x1836aa0),struct.pack('<Q',CTX))
    mu.hook_add(UC_HOOK_CODE,ret,begin=0xdc1040,end=0xdc1043); mu.hook_add(UC_HOOK_CODE,slen,begin=0xdc1440,end=0xdc1443); mu.hook_add(UC_HOOK_CODE,ret,begin=0x165abc,end=0x165abf); mu.hook_add(UC_HOOK_CODE,ret,begin=0x14ce74,end=0x14ce77)
    cur=[]; mu.hook_add(UC_HOOK_CODE,lambda uc,a,s,u: cur.append(f(uc,uc.reg_read(X[2]),2)+f(uc,uc.reg_read(X[3]),2)),begin=0x165abc,end=0x165abf)
    # window tables that a one-time initialiser fills
    G=0x18bbd60; mu.mem_write(G+0xb0,b'\1'); mu.mem_write(G+0x100,struct.pack('<10f',40,88,304,88,568,88,832,88,1096,88))
    for off,n in((0x540,1000),): 
        for k in range((0x8bf8-0x540)//0x48): mu.mem_write(O+0x540+k*0x48,struct.pack('<QI',e.vt,0x80300980))
    mu.mem_write(O+0x8c4d,b'Please choose a name for your hero.\0')
    def frame():
        cur.clear(); mu.mem_write(CTX+0x6098,struct.pack('<Q',LST)); mu.mem_write(CTX+0x60a0,struct.pack('<I',0)); mu.mem_write(CTX+0x60b8,b'\0'*8); e.call(0x2abd70,[O])
        n=i(mu,CTX+0x60a0); return [(q(mu,LST+24*k),q(mu,LST+24*k+8)) for k in range(n)]
    def letters(L,lo,hi):
        D=[]
        for a,b in L:
            if lo<=a-O<hi: D+=[(r[0],cell1(r[1])) for r in e.d1(a,(b-a)//0x48) if r[1][:2]!=(0.,0.) and r[1][0]>0.001]
        return D
    L=frame(); box=f(mu,O+0x28,4); print('DQH1 window',box,'draw entries',len(L)); ck(box==(356.,636.,1564.,1028.),'window',box); ck(f(mu,O+0x17c,1)[0]==356,'title bar'); print('  bar',f(mu,O+0x17c,4))
    D=letters(L,0x1e48,0x4128); print('  keys drawn',len(D),'right-most / lowest',keyscheck('dqh1',D,356+40,636+88,48,48,264))
    H=letters(L,0x6a38,0x8a00); print('  heading',''.join(s for _,s in H[::2]),round(min(a[0] for a,_ in H)),round(max(a[2] for a,_ in H)))
    def press(r,c,b): mu.mem_write(O+0x8d44,struct.pack('<3i',r,c,b)); return e.call(0x2b6a7c,[O])&0xff
    name=lambda: bytes(mu.mem_read(O+0x8c40,13)).split(b'\0')[0]
    ck(press(1,0,4)==0,'OK with an empty name')
    typ=''
    seq=[(r%6,c,r//6) for r in range(24) for c in range(5) if K['dqh1'][r][c]!=' ']
    for r,c,b in seq[:10]: press(r,c,b); typ+=K['dqh1'][b*6+r][c]
    ck(name()==to_game(typ,'cp932'),'typed',name(),typ); ck((i(mu,O+0x8d4c),i(mu,O+0x8d44),i(mu,O+0x8d48))==(4,1,0),'cursor on OK after ten letters')
    for r,c,b in seq: # every key
        press(r,c,b); k=to_game(K['dqh1'][b*6+r][c],'cp932'); ck(name()[-1:]==k and len(name())==10,'last letter replaced',name(),k)
    L=frame(); D=letters(L,0x4128,0x43f8); D=D[::2]; s=''.join(x for _,x in D); want=''.join(EXT.get(z,chr(z)) for z in name()); print('  name shown',s,'from',D[0][0][0],'to',D[-1][0][2],'cursor',f(mu,O+0x8c20,4),'box',f(mu,O+0x98,2)+f(mu,O+0xa0,2)); ck(s==want,'name shown',s,want)
    ck(press(1,0,4)==1 and mu.mem_read(O+0x8d3f,1)==b'\1','OK')
    for n in range(9,-1,-1): press(0,0,4); ck(len(name())==n,'back',n,name())
    ck(i(mu,O+0x8d50)==0,'index after deleting'); L=frame(); ck(not letters(L,0x4128,0x43f8),'empty name shows nothing')
    for t in('A','Éàüöéèêñçß','WWWWWWWWWW'):
        mu.mem_write(O+0x8c40,b'\0'*13); mu.mem_write(O+0x8d50,b'\0'*4)
        for ch in t: r=[(z%6,c,z//6) for z in range(24) for c in range(5) if K['dqh1'][z][c]==ch][0]; press(*r)
        L=frame(); D=letters(L,0x4128,0x43f8); D=D[::2]; s=''.join(x for _,x in D); print('  ',t,s,'text',D[0][0][0],'-',round(D[-1][0][2],1),'cursor',tuple(round(z,1) for z in f(mu,O+0x8c20,4))); ck(s==t,'name',s,t); ck(f(mu,O+0x8c28)[0]<766+384-10,'cursor outside the box')
    for b in range(5):
        for r,c in((0,0),(1,0)):
            mu.mem_write(O+0x8d44,struct.pack('<3i',r,c,b)); frame(); ck(cur[-1][0]==356+40+264*b-8 and cur[-1][1]==636+88+48*r-8 and cur[-1][2:]==((80. if b==4 else 48.),48.),'cursor place',b,r,cur[-1])
def dq2():
    e=Emu(build17.final()); mu=e.mu; mu.mem_map(BASE,0x400000); e.setup(36.); mu.mem_write(q(mu,0x183d708),struct.pack('<Q',CTX))
    mu.hook_add(UC_HOOK_CODE,ret,begin=0xdc1040,end=0xdc1043); mu.hook_add(UC_HOOK_CODE,slen,begin=0xdc1440,end=0xdc1443); cur=[]; box=[]
    def hb(uc,a,z,u): (box if a==0xad7760 else cur).append(f(uc,uc.reg_read(X[1 if a==0xad7760 else 2]),2)+f(uc,uc.reg_read(X[2 if a==0xad7760 else 3]),2)); ret(uc,a,z,u)
    for a in(0xad7760,0xad8100): mu.hook_add(UC_HOOK_CODE,hb,begin=a,end=a+3)
    mu.hook_add(UC_HOOK_CODE,ret,begin=0xad861c,end=0xad861f)
    for W,nm in((O+0x24b8,'hero screen'),(O+0x3b260,'online')):
        for k in range((0x22c8-0x270)//0x48): mu.mem_write(W+0x270+k*0x48,struct.pack('<QI',e.vt,0x80300980))
        mu.mem_write(W+0x2323,b'Please choose a name for your hero.\0'); mu.mem_write(W+0x2360,b'\0'*0x18); mu.mem_write(W+0x2310,b'\0'*19); bad=[]
        h=mu.hook_add(UC_HOOK_MEM_WRITE,lambda uc,t,a,z,v,u: bad.append(hex(a-W)) if BASE<=a<CTX and not W<=a<W+0x2378 else None)
        def frame():
            cur.clear(); box.clear(); mu.mem_write(CTX+0xc0a8,struct.pack('<Q',LST)); mu.mem_write(CTX+0xc0b0,b'\0'*8); mu.mem_write(CTX+0xc0d0,b'\0'*8); e.call(0xa75700,[W])
            n=i(mu,CTX+0xc0b0); L=[(q(mu,LST+24*k),q(mu,LST+24*k+8)) for k in range(n)]; ck(sum(b-a for a,b in L)==i(mu,CTX+0xc0b4),'byte count of the draw list'); return L
        def letters(L,lo,hi):
            D=[]
            for a,b in L:
                if lo<=a<hi: D+=[(r[0],cell2(r[1])) for r in e.draw(a,(b-a)//0x48) if r[1][:2]!=(0.,0.) and r[1][0]>0.001]
            return D
        L=frame(); print('DQH2',nm,'window',box[0],'draw entries',len(L)); ck(box[0]==(488.,636.,944.,392.),'window',box[0])
        P=q(mu,0x253e800); D=letters(L,P,P+0x3000); print('  keys drawn',len(D),'right-most / lowest',keyscheck('dqh2',D,488+40,636+88,36,48,196))
        H=letters(L,W+0x540,W+0x541); print('  heading',''.join(s for _,s in H[::2]),round(min(a[0] for a,_ in H)),round(max(a[2] for a,_ in H)))
        def press(r,c,b): mu.mem_write(W+0x2364,struct.pack('<3i',r,c,b)); return e.call(0xaa7198,[W])&0xff
        name=lambda: bytes(mu.mem_read(W+0x2310,19)).split(b'\0')[0].decode()
        ck(press(1,0,4)==0,'OK with an empty name'); seq=[(r%6,c,r//6) for r in range(24) for c in range(5) if K['dqh2'][r][c]!=' ']; typ=''
        for r,c,b in seq[:10]: press(r,c,b); typ+=K['dqh2'][b*6+r][c]
        ck(name()==typ,'typed',name(),typ); ck(struct.unpack('<3i',mu.mem_read(W+0x2364,12))==(1,0,4),'cursor on OK after ten letters')
        for r,c,b in seq: press(r,c,b); k=K['dqh2'][b*6+r][c]; ck(name()[-1]==k and len(name())<=10 and len(name().encode())<=18,'last letter replaced',name(),k)
        ck(press(1,0,4)==1 and mu.mem_read(W+0x2361,1)==b'\1','OK')
        for n in range(len(name())-1,-1,-1): press(0,0,4); ck(len(name())==n,'back',n,name())
        L=frame(); ck(not letters(L,W+0x270,W+0x540),'empty name shows nothing')
        for t in('A','Zoë','Éàüöéèêñç','WWWWWWWWWW','Abcdefghij','‘’“”♥♪'):
            mu.mem_write(W+0x2310,b'\0'*19); mu.mem_write(W+0x2370,b'\0'*4)
            for ch in t: press(*[(z%6,c,z//6) for z in range(24) for c in range(5) if K['dqh2'][z][c]==ch][0])
            L=frame(); D=letters(L,W+0x270,W+0x540); D=D[::2]; s=''.join(x for _,x in D); print('  ',t,s,'text',D[0][0][0],'-',round(D[-1][0][2],1),'cursor',tuple(round(z,1) for z in f(mu,W+0x22f0,4)),'box',box[1]); ck(s==(t if t!='Éàüöéèêñçß' else t[:9]),'name',s,t); ck(f(mu,W+0x22f8)[0]<box[1][0]+box[1][2]-10,'cursor outside the box')
        for b in range(5):
            for r,c in((0,0),(1,0)) + (((3,4),) if b<4 else ()):
                mu.mem_write(W+0x2364,struct.pack('<3i',r,c,b)); frame(); ck(cur[-1]==(488+40.+196*b+36*c-8,636+88.+48*r-8,80. if b==4 else 36.,48.),'cursor place',b,r,c,cur[-1])
        mu.hook_del(h); ck(not bad,'writes outside the window',sorted(set(bad))[:6])
dq1(); dq2(); print('wrong',len(err))
