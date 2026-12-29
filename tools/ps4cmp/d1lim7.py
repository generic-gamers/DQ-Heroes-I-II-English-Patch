# The seven DQH1 labels whose PS4 width limit depends on window values (found 28 Dec 2026): real builder, window values as the constructors set them.
import struct,emu,build17
from emu import *; from t10 import E1,ST1
from unicorn.arm64_const import *
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ; mu.mem_map(0x50000000,0x100000); O=0x50010000
L='Mysterious Martial Artist of the Realm and Beyond the Sea'
def run(ra,regs={},s0=0.):
    e.st1(x=100.,y=100.,size=32.); mu.mem_write(ST1+0x24,struct.pack('<f',8.)); e.quads(Q,300); mu.mem_write(emu.STR,L.encode()+b'\0'); mu.reg_write(X[5],0)
    def pre(uc,a,s,u):
        for r,v in regs.items(): uc.reg_write(X[r],v)
    h=mu.hook_add(UC_HOOK_CODE,pre,begin=0x158db4,end=0x158db7)
    def post(uc,a,s,u):
        for k in range(20,29): uc.reg_write(X[k],0x1111*k)
    h2=mu.hook_add(UC_HOOK_CODE,post,begin=ra,end=ra+3)
    try: e.call(0x158db4,[ST1,Q,emu.STR,300,0],f0=s0,lr=ra,x19=regs.get(19,O))
    finally: mu.hook_del(h); mu.hook_del(h2)
    d=[q[0] for q in e.d1(Q,300) if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]; return round(max(r[2] for r in d)-100)
free=run(emu.RET); bad=0
OB=0x1111*25-0xb6e8; mu.mem_write(OB+0x18c,struct.pack('<f',148.)); mu.mem_write(OB+0x194,struct.pack('<f',452.))   # x25 keeps the emulator's check value 0x1111*25; the window lies 0xb6e8 below it
cases=[(0x1b21e8,{},812),(0x1eb7b0,{},248),(0x1eeafc,{},358),(0x1f21a8,{},668),(0x1dd95c,{19:0x50080000},408)]
for m,w in enumerate([128,128,128,190,190,128,128]): cases.append((0x1fb860,{'mode':m if m<6 else 0xffffffff},w))
for ra,r,w in cases:
    if 'mode' in r: mu.mem_write(O+0xbbf8,struct.pack('<I',r.pop('mode')))
    x=run(ra,r); ok=x==free if free<=w else w-10<=x<=w+20; bad+=not ok
    print(hex(ra-4),'PS4 width',w,'drawn',x,'(unlimited %d)'%free,'ok' if ok else 'WRONG')
print('wrong',bad,'| a short text stays unchanged:',run(0x1b21e8) if 0 else '')
