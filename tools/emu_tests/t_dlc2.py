import harness,struct,sys,collections
from unicorn import *
from unicorn.arm64_const import *
sys.path.insert(0,'..')
import dqh2_dlc as D
p,_n=D.build(); c=D.CAVE
mu=harness.make(patches=p)
HEAP=[0x41000000]; mu.mem_map(0x41000000,0x1000000)
def alloc(n):
    a=HEAP[0]; HEAP[0]+=(n+15)&~15; return a
last=collections.deque(maxlen=40)
def tr(uc,addr,sz,ud): last.append(addr)
mu.hook_add(UC_HOOK_CODE,tr)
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
try: mu.emu_start(c,0x7ffff000,count=3000000)
except UcError as e: print('ERR',e,[hex(a) for a in list(last)[-25:]])

# full run from the add-on loader entry (no add-ons installed)
mu2=harness.make(patches=p); mu2.mem_map(0x41000000,0x1000000)
mu2.hook_add(UC_HOOK_CODE,plt,begin=0xdc0000,end=0xdc23ff); mu2.hook_add(UC_HOOK_CODE,plt,begin=0x19c,end=0x19f)
mu2.reg_write(UC_ARM64_REG_SP,0x40080000); mu2.reg_write(UC_ARM64_REG_LR,0x7ffff000); mu2.reg_write(UC_ARM64_REG_X0,0x41f00000)
mu2.emu_start(0x804e64,0x7ffff000,count=3000000)
mgr=struct.unpack('<Q',mu2.mem_read(0x18406b0,8))[0]
cnt=struct.unpack('<Q',mu2.mem_read(mgr+0xe68,8))[0]
print('returned',mu2.reg_read(UC_ARM64_REG_X0),'entries',cnt)
base=mgr+0x798; out=[]
for k in range(43):
    e=bytes(mu2.mem_read(base+8+k*0x28,0x28)); kind,idv=struct.unpack_from('<ii',e,0)
    if (kind,idv)!=(0,0) and kind in (0,1,2): out.append((kind,idv,e[8],e[9],e[10]))
print(out)

SAVE=0x50000000; mu2.mem_map(SAVE,0x400000)
res=[]
for k in range(2):
    mu2.reg_write(UC_ARM64_REG_SP,0x40080000); mu2.reg_write(UC_ARM64_REG_LR,0x7ffff000); mu2.reg_write(UC_ARM64_REG_X0,SAVE)
    try: mu2.emu_start(0x737d70,0x7ffff000,count=5000000)
    except UcError as e: print('ERR delivery',e,hex(mu2.reg_read(UC_ARM64_REG_PC))); break
    c1,c2=struct.unpack('<II',mu2.mem_read(SAVE+0x20aa7c,8))
    bit=(struct.unpack('<I',mu2.mem_read(SAVE+0x20a980+(998>>5)*4,4))[0]>>(998&31))&1
    res.append((c1,c2,bit))
print('delivery (balls, keys, claimed bit) per load:',res)

# costume grant (0x6e5e7c builds the reward list from the manager and runs 0x6e5f50); text/UI calls stubbed
GOTSAVE=struct.unpack('<Q',mu2.mem_read(0x1835f20,8))[0]
SV=0x52000000; mu2.mem_map(SV,0x400000); mu2.mem_write(GOTSAVE,struct.pack('<Q',SV)); mu2.mem_write(SV+0xc,struct.pack('<I',0x20))
def stub(uc,addr,sz,ud):
    uc.reg_write(UC_ARM64_REG_X0,0x30000800); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
for a in (0x7b956c,0x8a520c,0xa4afc4): mu2.hook_add(UC_HOOK_CODE,stub,begin=a,end=a)
FR=0x53000000; mu2.mem_map(FR,0x10000)
def bits():
    base=SV+0x23a2a8+0x2f394
    return [(struct.unpack('<I',mu2.mem_read(base+(i>>5)*4,4))[0]>>(i&31))&1 for i in (32,33)]
for k in range(2):
    mu2.reg_write(UC_ARM64_REG_SP,0x40080000); mu2.reg_write(UC_ARM64_REG_LR,0x7ffff000); mu2.reg_write(UC_ARM64_REG_X0,FR)
    msgs=[]
    h=mu2.hook_add(UC_HOOK_CODE,lambda uc,a,s,u: msgs.append(1),begin=0x6e60ec,end=0x6e60ec)
    try: mu2.emu_start(0x6e5e7c,0x7ffff000,count=5000000)
    except UcError as e: print('ERR costume',e,hex(mu2.reg_read(UC_ARM64_REG_PC))); break
    mu2.hook_del(h)
    print('boot',k+1,'costume bits 32,33 =',bits(),'notices shown =',len(msgs))
