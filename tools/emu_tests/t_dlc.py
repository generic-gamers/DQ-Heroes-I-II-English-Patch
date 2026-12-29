import harness,struct,sys
from unicorn import *
from unicorn.arm64_const import *
sys.path.insert(0,'/home/claude/w/repo/DQHeroes-I-II-English-Patch/tools')
import dqh2_dlc as D
def run(pre_count=0):
    p,_n=D.build(); c=D.CAVE
    mu=harness.make(patches=p)
    calls=[]
    def plt(uc,addr,sz,ud):
        x=lambda r: uc.reg_read(r)
        if addr==0xdc1d70:
            uc.mem_write(x(UC_ARM64_REG_X0),bytes([x(UC_ARM64_REG_X1)&0xff])*x(UC_ARM64_REG_X2))
        elif addr==0xdc0ab0:
            n=x(UC_ARM64_REG_X2); uc.mem_write(x(UC_ARM64_REG_X0),bytes(uc.mem_read(x(UC_ARM64_REG_X1),n)))
        elif addr==0xdc1040: uc.reg_write(UC_ARM64_REG_X0,1)
        elif addr==0x19c: uc.reg_write(UC_ARM64_REG_X0,0)
        else: calls.append(hex(addr)); uc.reg_write(UC_ARM64_REG_X0,0)
        uc.reg_write(UC_ARM64_REG_PC,x(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,plt,begin=0xdc0000,end=0xdc23ff)
    mu.hook_add(UC_HOOK_CODE,plt,begin=0x19c,end=0x19f)
    mgr=struct.unpack('<Q',mu.mem_read(0x18406b0,8))[0]; guard=struct.unpack('<Q',mu.mem_read(0x18418f0,8))[0]
    mu.reg_write(UC_ARM64_REG_SP,0x40080000); mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    mu.reg_write(UC_ARM64_REG_X22,1)
    try: mu.emu_start(c,0x7ffff000,count=2000000)
    except UcError as e: return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)),calls)
    cnt=struct.unpack('<Q',mu.mem_read(mgr+0xe68,8))[0]
    # walk list from head [mgr+0xe58] following +0x20? print nodes
    node=struct.unpack('<Q',mu.mem_read(mgr+0xe58,8))[0]; out=[]
    seen=0
    # the ordered list: find first (leftmost) via +0x18? dump all fixed slots instead
    base=mgr+0x798
    for k in range(43):
        e=bytes(mu.mem_read(base+8+k*0x28,0x28))
        kind,idv=struct.unpack_from('<ii',e,0)
        if kind!=-1 or idv!=-1: out.append((kind,idv,e[8],e[9],e[10]))
    return cnt,out,calls,hex(mu.reg_read(UC_ARM64_REG_X0)),hex(guard),hex(mgr)
print(run())

def run_delivery():
    p,_n=D.build(); c=D.CAVE
    mu=harness.make(patches=p)
    def plt(uc,addr,sz,ud):
        x=lambda r: uc.reg_read(r)
        if addr==0xdc1d70: uc.mem_write(x(UC_ARM64_REG_X0),bytes([x(UC_ARM64_REG_X1)&0xff])*x(UC_ARM64_REG_X2))
        elif addr==0xdc0ab0:
            n=x(UC_ARM64_REG_X2); uc.mem_write(x(UC_ARM64_REG_X0),bytes(uc.mem_read(x(UC_ARM64_REG_X1),n)))
        elif addr==0xdc1040: uc.reg_write(UC_ARM64_REG_X0,0 if uc.mem_read(x(UC_ARM64_REG_X0),1)[0] else 1)
        elif addr==0xdc2390: uc.mem_write(x(UC_ARM64_REG_X0),b'\x01')
        else: uc.reg_write(UC_ARM64_REG_X0,0)
        uc.reg_write(UC_ARM64_REG_PC,x(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,plt,begin=0xdc0000,end=0xdc23ff); mu.hook_add(UC_HOOK_CODE,plt,begin=0x19c,end=0x19f)
    mu.reg_write(UC_ARM64_REG_SP,0x40080000); mu.reg_write(UC_ARM64_REG_LR,0x7ffff000); mu.reg_write(UC_ARM64_REG_X22,1)
    mu.emu_start(c,0x7ffff000,count=2000000)
    SAVE=0x50000000; mu.mem_map(SAVE,0x400000)
    res=[]
    for k in range(2):   # second load must not add again (delivered bit)
        mu.reg_write(UC_ARM64_REG_SP,0x40080000); mu.reg_write(UC_ARM64_REG_LR,0x7ffff000); mu.reg_write(UC_ARM64_REG_X0,SAVE)
        mu.emu_start(0x737d70,0x7ffff000,count=2000000)
        c1,c2=struct.unpack('<II',mu.mem_read(SAVE+0x20aa7c,8))
        bit=(struct.unpack('<I',mu.mem_read(SAVE+0x20a980+(998>>5)*4,4))[0]>>(998&31))&1
        res.append((c1,c2,bit))
    return res
print('delivery',run_delivery())
