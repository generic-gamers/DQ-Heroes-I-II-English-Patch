# DQH1: letters beyond the array (real game code, patched)
import sys,struct,emu,pickle
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *
import build17
ST1=0x31180000; VT1=0x17b39f0
class E1(emu.Emu):
    def __init__(s,recs):
        super().__init__(recs)
        def h(uc,a,sz,u):
            if a==0x14f504: uc.reg_write(emu.X[0],0x1234)
            elif a==0x14f284:
                assert uc.reg_read(emu.X[0])==0x1234 and uc.reg_read(emu.X[1])==16 and uc.reg_read(emu.X[3])&255==1
                s.allocs+=1; s.allocsz=uc.reg_read(emu.X[2]); uc.reg_write(emu.X[0],emu.HEAP)
            uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
        for a in (0x14f504,0x14f284): s.mu.hook_add(UC_HOOK_CODE,h,begin=a,end=a+3)
        s.vt=VT1
    def st1(s,x=640.,y=80.,size=32.,al=0):
        f=lambda o,v:s.mu.mem_write(ST1+o,struct.pack('<f',v)); i=lambda o,v:s.mu.mem_write(ST1+o,struct.pack('<i',v))
        s.mu.mem_write(ST1,b'\0'*0x400)
        for o,v in ((8,x),(0xc,y),(0x10,size),(0x14,size),(0x18,size/2),(0x1c,size),(0x20,size/32),(0x28,1920.),(0x4c,10.),(0x58,x),(0x5c,y),(0x60,size),(0x64,size)): f(o,v)
        for o,v in ((0x30,0xe),(0x34,0xe),(0x38,0xf),(0x3c,0xf),(0x40,1),(0x44,al)): i(o,v)
        s.mu.mem_write(ST1+0x56,b'\1')
    def b1(s,a,t,cap,w4=0,**k): s.st1(**k); s.mu.reg_write(emu.X[5],0); return s.call(0x158db4,[ST1,a,s.text(t),cap,w4])
    def d1(s,a,n):
        s.draws=[]; q=a; end=a+n*0x48; L=0x31200000; s.mu.mem_write(L,b'\0'*0xc100)
        while q!=end: q=s.call(0x1a8494,[q,0x31250000,L]); assert q<=end
        return s.draws
if __name__=='__main__':
    base=pickle.load(open('/tmp/w/base11a.pkl','rb')); A=emu.OBJ
    for nm,recs in(('v1.22',base),('new',build17.final())):
        e=E1(recs); print('==',nm)
        for t,c in(('Adventure Log',8),('Please choose a name.',15),('Camera Settings',8),('Control Method',8)):
            for w4 in(0,1):
                e.quads(A,c); n=e.b1(A,t,c,w4); d=e.d1(A,c); L=emu.letters(e,d)
                print(repr(t),'cap',c,'n',n,repr(L),'width',round(max(r[2] for r,u,q in d)-min(r[0] for r,u,q in d)) if d else None)
    print('allocations',e.allocs,'bytes',e.allocsz)
