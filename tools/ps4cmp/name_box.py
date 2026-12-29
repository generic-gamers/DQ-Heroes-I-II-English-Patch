# Name entry box of both games: real layout routines (DQH1 0x2b6648, DQH2 0xaa7d0c), build 34 and new. Box, letters, cursor; PS4 values.
import sys,struct
from d2five import *
from t10 import E1,ST1,VT1
import t10
f=lambda mu,a,n=1: struct.unpack('<%df'%n,mu.mem_read(a,4*n))
old=ips('/tmp/w/port/internal_34.ips'); new=build17.final()
def d1(rec,name,cur=None):
    e=E1(rec); mu=e.mu; mu.mem_map(0x50000000,0x100000); O=0x50010000; bad=[]
    mu.mem_write(O,b'\0'*0x9000); p=struct.unpack('<Q',mu.mem_read(0x183f9f8,8))[0]; mu.mem_write(p,struct.pack('<Q',ST1)); e.st1()
    q=struct.unpack('<Q',mu.mem_read(0x1839a68,8))[0]; mu.mem_write(q,b'\0'*8)
    for i in range(7): mu.mem_write(O+0x8a00+i*0x48,struct.pack('<QI',e.vt,0x80000980)+struct.pack('<15f',*[77.]*15))   # stale letters of an earlier name
    b=name.encode('cp932'); mu.mem_write(O+0x8c40,b+b'\0'); mu.mem_write(O+0x8d50,struct.pack('<i',min(len(b),6)))
    g=0x18bbd60; 
    h=mu.hook_add(UC_HOOK_MEM_WRITE,lambda uc,t,a,z,v,u: bad.append(hex(a-O)) if O<=a<O+0x20000 and not a<O+0x8d60 else None)
    e.call(0x2b6648,[O]); mu.hook_del(h)
    QA=O+0x8a00; D=e.d1(QA,7); vis=D; stale=[r for r in D if r[0]==(77.,)*4]
    return dict(box=f(mu,O+0x98,2)+f(mu,O+0xa0,2),text=emu.letters(e,vis),x=[round(r[0][0]) for r in vis],right=max([r[0][2] for r in vis],default=0),cursor=tuple(round(v,1) for v in f(mu,O+0x8c20,4)),bad=len(bad),stale=len(stale),shown=sum(struct.unpack('<I',mu.mem_read(QA+i*0x48+8,4))[0]>>24&1 for i in range(7)))
import emu
def d2(rec,name):
    e=Emu(rec); mu=e.mu; mu.mem_map(0x50000000,0x200000); O=0x50010000; W=O+0x3b260; mu.mem_write(O,b'\0'*0x100000); bad=[]
    box=[]
    def hb(uc,a,z,u): box.append(f(uc,uc.reg_read(X[1]),2)+f(uc,uc.reg_read(X[2]),2)); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,hb,begin=0xad7760,end=0xad7763)
    e.setup(36.,0,0,1,0,1920.,0.); A=W+0x1b78
    for i in range(7): mu.mem_write(A+i*0x48,struct.pack('<QI',e.vt,0x80000980)+struct.pack('<15f',*[77.]*15))
    b=name.encode(); mu.mem_write(W+0x2310,b+b'\0'); mu.mem_write(W+0x2370,struct.pack('<i',min(len(name),6)))
    h=mu.hook_add(UC_HOOK_MEM_WRITE,lambda uc,t,a,z,v,u: bad.append(hex(a-W)) if O<=a<O+0x100000 and not W<=a<W+0x2378 else None)
    e.call(0xaa7d0c,[W]); mu.hook_del(h); QA=A; D=e.draw(A,7); vis=D; stale=[r for r in D if r[0]==(77.,)*4]
    return dict(box=box[0],text=emu.letters(e,vis),x=[round(r[0][0]) for r in vis],right=max([r[0][2] for r in vis],default=0),cursor=tuple(round(v,1) for v in f(mu,W+0x22f0,4)),bad=len(bad),stale=len(stale),shown=sum(struct.unpack('<I',mu.mem_read(QA+i*0x48+8,4))[0]>>24&1 for i in range(7)))
if __name__=='__main__':
    # box, text start, cursor width; PS4: DQH1 0x2a4150 (cursor behind the whole name), DQH2 0xaf7e00 (at full length under the last letter)
    W={}; err=0; N=['','A','Lazarel','lazarel','ABBBBBB','WWWWWWW','iiiiiii','Ab c','Qg']+['x'*k for k in range(1,8)]
    for g,fn,box,x0,cw in(('DQH1',d1,(766.,552.,1150.,632.),800,20),('DQH2',d2,(782.,552.,352.,80.),816,30)):
        w={c:fn(new,c+'|')['cursor'][0] for c in set(''.join(N))}; w={c:v-x0-(fn(new,'|')['cursor'][0]-x0) for c,v in w.items()}   # letter widths
        for nm in N+(['Élodie','Zoé','Éééééé','Éàüöéèê'] if g=='DQH2' else []):
            r=fn(new,nm); k=nm if g=='DQH1' else nm[:6]; cx=r['cursor']; p=[]
            if r['box']!=box: p.append('box')
            if r['bad'] or r['stale']: p.append('writes/stale')
            if r['shown']!=len(nm.replace(' ','')) and r['shown']!=len(nm): p.append('letters %d'%r['shown'])
            if nm and min(r['x'])!=x0: p.append('text start')
            if all(c in w for c in k) and abs(cx[0]-x0-sum(w[c] for c in k))>.6: p.append('cursor %s, expected %.1f'%(cx[0],x0+sum(w[c] for c in k)))
            if (cx[1],round(cx[2]-cx[0],1),cx[3])!=(612.,cw,616.): p.append('cursor size')
            if cx[2]>box[0]+(384 if g=='DQH1' else 352)-16: p.append('cursor outside')
            err+=bool(p); print(g,repr(nm),'cursor',cx,'letters',r['shown'],p or 'ok')
    print('wrong',err)
