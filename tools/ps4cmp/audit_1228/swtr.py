import struct,emu,build17
from unicorn import *
from t10 import E1,ST1
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ; T=[]
mu.hook_add(UC_HOOK_CODE,lambda u,a,s,d:T.append(a))
def tr(t,meas=0):
    mu.mem_write(emu.STR,t+b'\0'*4); e.st1(x=100.,y=100.,size=32.); e.quads(Q,20); T.clear()
    if meas:
        O=0x31094000; mu.mem_write(O,struct.pack('<4f',32,32,0,0)); mu.reg_write(emu.X[5],1); mu.reg_write(emu.X[6],0); e.call(0x15dcb8,[ST1,emu.STR,O,O+8,0],f0=0.,f1=1920.,lr=0x17e04c); print(struct.unpack('<2f',mu.mem_read(O+8,8)))
    else: mu.reg_write(emu.X[5],0); e.call(0x158db4,[ST1,Q,emu.STR,20,0],lr=0x17e04c)
    return list(T)
for m in(0,1):
    a,b,c=set(tr(b'n\x1bMUw',m)),set(tr(b'n\x1bMVw',m)),set(tr(b'n\x1bMKw',m)); print(m,'U only',[hex(x) for x in sorted(a-b-c)],'V only',[hex(x) for x in sorted(b-a-c)],'K only',[hex(x) for x in sorted(c-a-b)][:20]); print('UV',[hex(x) for x in sorted(a&b-c)][:80])
