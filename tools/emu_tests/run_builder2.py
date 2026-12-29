import harness,struct,sys,random
from unicorn import *
from unicorn.arm64_const import *
sys.path.insert(0,'/home/claude/w/repo/DQHeroes-I-II-English-Patch/tools')
import dqh2_wrap as W
def f2u(f): return struct.unpack('<I',struct.pack('<f',f))[0]
OBJ=0x30000000; STR=0x30050000; QUAD=0x30060000
def run(s,width,scale=2.0,patched=True,flag=1,cap=None,revert=False):
    pt={}
    if revert: pt[W.HOOK]=bytes.fromhex('c9020039')[:0] or W.asm('ldrb w9, [x22]',W.HOOK)
    if patched:
        b,c=W.build(); pt[c]=b; pt[W.HOOK]=W.asm(f'b {c:#x}',W.HOOK)
    mu=harness.make(patches=pt)
    mu.mem_write(STR,s.encode('utf-8')+b'\0')
    def wf(off,v): mu.mem_write(OBJ+off,struct.pack('<f',v))
    wf(0x27e4c,100.0); wf(0x27e50,50.0); wf(0x27e64,scale); wf(0x27e68,4.0); wf(0x27e6c,width)
    mu.mem_write(OBJ+0x27e8c,bytes([flag]))
    brk=[]
    def hook(uc,addr,sz,ud):
        if addr==0xdc1d70:
            p=uc.reg_read(UC_ARM64_REG_X0); n=uc.reg_read(UC_ARM64_REG_X2); v=uc.reg_read(UC_ARM64_REG_X1)&0xff
            uc.mem_write(p,bytes([v])*n); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
        elif addr==0x8afe8c: brk.append(uc.reg_read(UC_ARM64_REG_X21)-STR)
        elif addr==0x8b00d4: brk.append(('m',uc.reg_read(UC_ARM64_REG_X21)-STR-1))
    mu.hook_add(UC_HOOK_CODE,hook,begin=0xdc1d70,end=0xdc1d74)
    mu.hook_add(UC_HOOK_CODE,hook,begin=0x8afe8c,end=0x8afe90); mu.hook_add(UC_HOOK_CODE,hook,begin=0x8b00d4,end=0x8b00d8)
    mu.reg_write(UC_ARM64_REG_SP,0x40080000)
    mu.reg_write(UC_ARM64_REG_X0,OBJ); mu.reg_write(UC_ARM64_REG_X1,QUAD); mu.reg_write(UC_ARM64_REG_X2,STR)
    mu.reg_write(UC_ARM64_REG_X3,cap or len(s)+10); mu.reg_write(UC_ARM64_REG_X4,0)
    mu.reg_write(UC_ARM64_REG_Q0,f2u(0.0)); mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    try: mu.emu_start(0x8af9dc,0x7ffff000,count=5000000)
    except UcError as e: return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)))
    tab=struct.unpack('<I',mu.mem_read(0,4))[0]
    gp=struct.unpack('<Q',mu.mem_read(0x1837000+0x8a8,8))[0]
    T=[struct.unpack('<f',mu.mem_read(gp+4*i,4))[0] for i in range(96)]
    return brk,T
if __name__=='__main__':
    s='The quick brown fox jumps over the lazy dog and keeps running through the forest'
    for p in (False,True):
        r=run(s,300.0,patched=p); print(p,r[0] if r[0]=='ERR' else r[0])
        if r[0]=='ERR': print(r)
