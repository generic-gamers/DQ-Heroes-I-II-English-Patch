import harness,struct,sys
from unicorn import *
from unicorn.arm64_const import *
def f2u(f): return struct.unpack('<I',struct.pack('<f',f))[0]
def run_builder(s, width, size=32.0, gap=4.0, patches=None, mu=None, cap=400, shrink=0.0):
    mu=mu or harness.make(patches=patches)
    OBJ=0x30000000; STR=0x30080000; QUAD=0x30090000; 
    mu.mem_write(STR,s.encode('cp932')+b'\0')
    mu.mem_write(OBJ,b'\0'*0x800)
    def wf(off,v): mu.mem_write(OBJ+off,struct.pack('<f',v))
    wf(8,100.0); wf(0xc,50.0); wf(0x10,size); wf(0x14,0.0); wf(0x18,size/2); wf(0x20,size*struct.unpack('<f',mu.mem_read(0x100c000+0xb2c,4))[0])
    wf(0x24,gap); wf(0x28,width)
    mu.mem_write(OBJ+0x44,struct.pack('<I',0))   # alignment mode 0
    mu.mem_write(QUAD,b'\0'*(0x48*(cap+4)))
    def hook(uc,addr,sz,ud):
        if addr==0xdc1d70:
            p=uc.reg_read(UC_ARM64_REG_X0); n=uc.reg_read(UC_ARM64_REG_X2); v=uc.reg_read(UC_ARM64_REG_X1)&0xff
            uc.mem_write(p,bytes([v])*n); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,hook,begin=0xdc1d70,end=0xdc1d74)
    mu.reg_write(UC_ARM64_REG_SP,0x40080000)
    mu.reg_write(UC_ARM64_REG_X0,OBJ); mu.reg_write(UC_ARM64_REG_X1,QUAD); mu.reg_write(UC_ARM64_REG_X2,STR)
    mu.reg_write(UC_ARM64_REG_X3,cap); mu.reg_write(UC_ARM64_REG_X4,0)
    mu.reg_write(UC_ARM64_REG_Q0,f2u(shrink)); mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    try: mu.emu_start(0x158db4,0x7ffff000,count=5000000)
    except UcError as e: return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)))
    n=mu.reg_read(UC_ARM64_REG_X0)&0xffffffff
    quads=[]
    for i in range(min(cap,len(s)+8)):
        q=mu.mem_read(QUAD+i*0x48,0x48)
        x,y=struct.unpack_from('<ff',q,0x30)
        flags=struct.unpack_from('<I',q,8)[0]
        quads.append((x,y,flags))
    return n,quads
if __name__=='__main__':
    s='Hello world this is a test of wrapping'
    r=run_builder(s,200.0)
    print(r[0] if r[0]=='ERR' else r[0])
    if r[0]!='ERR':
        for ch,q in zip(s,r[1]): print(repr(ch),q)
