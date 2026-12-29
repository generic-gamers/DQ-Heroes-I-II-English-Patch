import struct,emu,build17
from emu import *
e=Emu(build17.final()); Q=emu.OBJ
for t in ('n\\eMUw','n\\eMVw','n\\eMWw','n\\eMKw','n w'):
    e.setup(size=36.); a=e.text(t); e.quads(Q,20); n=e.call(0x8af9dc,[emu.STATE if False else STATE,Q,a,20,0])&0xff
    print(repr(t),n,[[round(v,2) for v in struct.unpack('<4f',e.mu.mem_read(Q+0x48*k+0x28,16))] for k in range(n)])
