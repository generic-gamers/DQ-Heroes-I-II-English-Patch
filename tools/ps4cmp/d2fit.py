# Build 34: PS4 width limits. 1) every changed instruction loads the code of the intended width; 2) for every width, the real builder gives exactly the same letters
#    with the code -k as with the width itself; 3) texts that fit are unchanged compared with "no limit"; 4) no text is wider than its limit
import sys; sys.path.insert(0,'/tmp/w')
from d2five import *
from sites34 import SITES
import struct,re
P=dict(build17.final())
def words(a):
    for x,b in P.items():
        if x<=a<x+len(b): return struct.unpack_from('<I',b,a-x)[0]
LV=build17._LV; bad=0; S=set()
for a,v in build17._LS.items():
    w=words(a); k=next(k for k in range(1,32) if struct.pack('<I',w)==build17.asm(f'fmov s0,#-{k}.0',a)); bad+=LV[k-1]!=v
print('changed instructions',len(build17._LS),'wrong width',bad)
def run(e,t,w,font,ra):
    Q=0x31320000; e.setup(font,0,0,0,0,1920.,0.); e.mu.mem_write(STATE+0x27e64,struct.pack('<f',font/36)); e.wf(0x27e5c,font/1.5); n=min(len(t),1000)+2; e.quads(Q,n)
    e.call(0x8af9dc,[STATE,Q,e.text(t),n,0],f0=w,lr=ra); return e.draw(Q,n)
if __name__=='__main__':
    e=Emu(build17.final()); T=sorted({r[8] for r in A if r[8] and 0<len(r[8])<=70 and '\n' not in r[8] and '<' not in r[8] and '%' not in r[8]}); T=T[::max(1,len(T)//250)]
    FONT={160:24,240:24,534:30,300:36,336:28,140:30}
    for v in LV:
        d=u=nr=0; m=-9999
        for t in T:
            f=FONT.get(v,30); z=run(e,t,0.,f,0x8c6198); p=run(e,t,float(v),f,0x8c6198); c=run(e,t,-float(LV.index(v)+1),f,0x8c6198)
            d+=c!=p; X=lambda q:max(x[0][2] for x in q)-min(x[0][0] for x in q) if q else 0
            if X(z)<=v-2: u+=c!=z
            else: nr+=1
            m=max(m,X(c)-v)
        print('width',v,'texts',len(T),'| code differs from width:',d,'| fitting text changed:',u,'| narrowed',nr,'| drawn cells beyond the limit, at most (px)',round(m,1))
