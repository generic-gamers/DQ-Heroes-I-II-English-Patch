# table format change in build 31: every window of build 30 must draw the same quads
import random,re
from d2five import *
old=Emu(ips('/tmp/w/port/internal_30.ips')); new=Emu(build17.final())
RA=[int(x,16) for x in re.findall(r'S\((0x[0-9a-f]+)',open('/tmp/w/port/tab.c').read().split('noover')[0])]; assert len(RA)==29   # 29 since 28 Dec 2026 (hero select 0xad6884)
RA=RA[:23]+[0x8dade4,0x9003ff,0x982ddd]; random.seed(5); T=random.sample([r[8] for r in A if len(r[8])>20],45)
def one(e,ra,t,sz):
    e.setup(sz,0,0,1,0,1920.,8.); e.quads(Q,400); X19=0x31360000; e.mu.mem_write(X19+0x90,struct.pack('<f',620.)); 
    n=e.call(0x8af9dc,[STATE,Q,e.text(t),400,0],f0=700.,lr=ra&~3,x19=X19); return n,bytes(e.mu.mem_read(Q,n*0x48))
b=c=0; PER={}
for ra in RA:
    for t in T:
        for sz in(24.,30.):
            c+=1; d=one(old,ra,t,sz)!=one(new,ra,t,sz); b+=d
            if d: PER[ra]=PER.get(ra,0)+1
print("cases",c,"different",b,{hex(k):v for k,v in PER.items()})
a,z=dict(ips('/tmp/w/port/internal_30.ips')),dict(build17.final()); print('changed records',[(hex(k),len(z.get(k,b'')),len(a.get(k,b''))) for k in sorted(set(a)|set(z)) if a.get(k)!=z.get(k)])
