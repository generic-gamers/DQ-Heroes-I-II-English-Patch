# name plate of the DQH2 battle balloon: real function 0xabf3d4, program build 30 and the current one
import re
from d2five import *
class U: pass
def env(rec):
    e=Emu(rec); mu=e.mu; P=0x31240000
    c=struct.unpack('<Q',mu.mem_read(0x183d740 if 0 else 0x183b740,8))[0]
    return e
def run(e,name,w=1):
    mu=e.mu; O=0x31360000; mu.mem_write(O,b'\0'*0x800); e.quads(O+0x120,16); e.setup(24.,0,0,1,0,1920.,0.)
    for a,v in ((0x31220000,(192.,112.)),(0x31220100,(772.,126.))): mu.mem_write(a,struct.pack('<ff',*v))
    s=0x31301000; mu.mem_write(s,name.encode()+b'\0')
    e.call(0xabf3d4,[O,0x31220000,0x31220100,s,1,0,0])
    pl=struct.unpack('<4f',mu.mem_read(O+0xb8+PO,16)); D=e.draw(O+0x120,16)[::2]
    return pl,min(d[0][0] for d in D),max(d[0][2] for d in D),letters(e,D)
PO=0x2c
if __name__=='__main__':
    N=sorted({r[8] for r in A if r[2] in(3,4,6)},key=len)
    old=env(ips('/tmp/w/port/internal_30.ips')); new=env(build17.final())
    if len(sys.argv)>1:
        run(new,'Moustachioed Merchant'); d=new.mu.mem_read(0x31360000+0xb8,0x68); print([round(x,3) for x in struct.unpack('<26f',d)])
    bad=[]; big=[]
    for n in N:
        o=run(old,n); w=run(new,n); 
        pw=lambda r:(r[0][2]-r[0][0]); gap=lambda r:(r[1]-r[0][0],r[0][2]-r[2])
        if pw(w)>289: big.append((n,round(pw(o)),[round(x) for x in gap(o)],round(pw(w)),[round(x) for x in gap(w)]))
        elif o!=w: bad.append((n,'short name changed'))
        if min(gap(w))<18: bad.append((n,[round(x) for x in gap(w)],round(pw(w))))
    print('names',len(N),'wider plate',len(big),'problems',len(bad),bad[:8])
    for b in big[:4]+big[-14:]: print(b)
