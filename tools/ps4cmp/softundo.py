# Does the "undo hand-made breaks" step of wrapfit (port.c) remove line breaks that are in the PS4 text itself? (DQH2; real program, all windows of the table)
import struct,collections
from d2five import *
e=Emu(build17.final()); mu=e.mu; F=build17.SYM['wrapfit']; BUF=0x31340000; SC=0x31350000
R=[r for r in A if '\n' in r[8]]
def fit(t,w,l,size):
    e.setup(size,0,0,1,0,1920.,0.); b=t.replace('\\e','\x1b').encode(); mu.mem_write(BUF,b+b'\0'*8); mu.mem_write(SC,struct.pack('<2f',size,size))
    e.call(F,[STATE,BUF,SC,l],f0=w); s=struct.unpack('<f',struct.pack('<I',mu.reg_read(UC_ARM64_REG_S0)))[0]
    o=bytes(mu.mem_read(BUF,len(b))); return b,o,s

def lost(b,o): return [i for i,c in enumerate(b) if c==10 and o[i]!=10]
import sys
if __name__=='__main__':
    for ent,cases in {42:[(w,3) for w in(740.,800.,880.,960.,992.,1040.,1100.)],44:[(330.,2),(360.,0),(376.,2),(450.,4),(490.,4)],36:[(466.,2),(600.,2),(800.,0)],37:[(740.,3),(644.,3)],20:[(376.,2),(490.,4),(596.,0)],21:[(318.,3),(360.,0)],18:[(300.,3),(294.,3),(330.,3)]}.items():
        T=[r for r in R if r[2]==ent]
        for w,l in cases:
            hit=[]
            for r in T:
                b,o,s=fit(r[8],w,l,30. if ent!=42 else 36.)
                if lost(b,o): hit.append((r[0],s,o.decode().replace('\x1b','\\e')))
            print('entry',ent,'width',w,'lines',l,'rows',len(T),'lost a PS4 break:',len(hit)); [print('     ',h) for h in hit[:4]]
