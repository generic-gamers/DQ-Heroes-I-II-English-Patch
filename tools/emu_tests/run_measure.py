import harness,struct,sys
from unicorn import *
from unicorn.arm64_const import *
def f2u(f): return struct.unpack('<I',struct.pack('<f',f))[0]
def u2f(u): return struct.unpack('<f',struct.pack('<I',u))[0]
def run_measure(s, maxw, size=32.0, lineh=0.0, patches=None, entry=0x15dcb8, trace=False, mu=None):
    mu=mu or harness.make(patches=patches)
    OBJ=0x30000000; STR=0x30010000; PRM=0x30020000; OUT=0x30030000
    mu.mem_write(STR,s.encode('cp932')+b'\0')
    mu.mem_write(PRM,struct.pack('<ff',size,0.0)+b'\0'*0x40)
    mu.mem_write(OUT,b'\0'*16)
    # memset hook
    def hook(uc,addr,sz,ud):
        if addr==0xdc1d70:
            p=uc.reg_read(UC_ARM64_REG_X0); n=uc.reg_read(UC_ARM64_REG_X2); v=uc.reg_read(UC_ARM64_REG_X1)&0xff
            uc.mem_write(p,bytes([v])*n); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,hook,begin=0xdc1d70,end=0xdc1d74)
    mu.reg_write(UC_ARM64_REG_SP,0x40080000)
    mu.reg_write(UC_ARM64_REG_X0,OBJ); mu.reg_write(UC_ARM64_REG_X1,STR); mu.reg_write(UC_ARM64_REG_X2,PRM); mu.reg_write(UC_ARM64_REG_X3,OUT)
    mu.reg_write(UC_ARM64_REG_X6,0)
    # s0, s1 via q regs
    mu.reg_write(UC_ARM64_REG_Q0,f2u(lineh)); mu.reg_write(UC_ARM64_REG_Q1,f2u(maxw))
    mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    try:
        mu.emu_start(entry,0x7ffff000,count=2000000)
    except UcError as e:
        return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)))
    w,h=struct.unpack('<ff',mu.mem_read(OUT,8))
    return w,h,mu.reg_read(UC_ARM64_REG_X0)&0xffffffff
if __name__=='__main__':
    for s in ('Hello world','This is a test of the word wrap routine'):
        print(s,run_measure(s,200.0))
