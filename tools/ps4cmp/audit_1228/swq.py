import struct,emu,build17
from t10 import E1,ST1
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ
for t in (b'n\x1bMUw',b'n\x1bMVw',b'n\x1bMKw',b'n\x1bMTw',b'n\x1bMWw'):
    mu.mem_write(emu.STR,t+b'\0'*4); e.st1(x=100.,y=100.,size=32.); e.quads(Q,20); mu.reg_write(emu.X[5],0); n=e.call(0x158db4,[ST1,Q,emu.STR,20,0],lr=0x31300000 if 0 else 0x17e04c); print(t,n&0xff)
    for k in range(4): print('  ',[round(x,4) for x in struct.unpack('<8f',mu.mem_read(Q+0x48*k+0x18,32))],hex(struct.unpack('<Q',mu.mem_read(Q+0x48*k+0x10,8))[0]))
