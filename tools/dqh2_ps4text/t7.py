# measuring calls of wrapping windows see the wrapped text
from emu import *
import struct
e=Emu(build17.final()); e.setup(); s="A straightforward description that is a good deal longer than the window it has to go into, so it must wrap."
SC=0x31314000; O=0x31314010
def m(ra,txt):
    e.mu.mem_write(SC,struct.pack('<ff',30,30)); e.mu.mem_write(O,bytes(8))
    fn=build17.SYM['entry_meas'] if ra else 0x8b5e4c
    n=e.call(fn,[STATE,e.text(txt),SC,O,1],lr=ra or RET); return n,struct.unpack('<ff',e.mu.mem_read(O,8))
try:
    print('plain',m(0,s)); 
    for ra in (0x8eb10c,0x8f2d64,0xa18320,0xac0ec4): print(hex(ra),m(ra,s),'short:',m(ra,'Attack'),'plain short:',m(0,'Attack'))
except Exception as x: print(repr(x))
