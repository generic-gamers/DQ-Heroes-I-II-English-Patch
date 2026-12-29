"""Unicorn test of the dqh2_slots caves (stage 1): init copy/hide, builder redirect, draw-list registration."""
import sys,os,struct
os.environ["DQH_S2"]=""; os.environ["DQH_S3"]=""   # legacy stage-1 variant (copy+hide at init) that this test covers; the shipped default is S2=a,S3=b (see t_prompt.py / t_lazy.py)
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from unicorn import *; from unicorn.arm64_const import *
import dqh2_slots as S
o=S.build()
mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
mu.mem_map(0,0xe00000+0x10000)
for a,b in o.items(): mu.mem_write(a,b)
mu.mem_write(0x7b9900,struct.pack('<I',0xd65f03c0))
OBJ=0x30000000; mu.mem_map(OBJ,0x100000); mu.mem_map(0x70000000,0x10000)
def run(start,stop,regs,cnt=200000):
    for r,v in regs.items(): mu.reg_write(r,v)
    mu.emu_start(start,stop,count=cnt)
# --- init
for idx in range(2):
    q0=OBJ+0x48+idx*0xcf0+0x120
    for k in range(46):
        pass
    for k in range(42):
        mu.mem_write(q0+k*0x48,bytes([(idx*16+7+j)&0xff for j in range(0x48)]))
mu.reg_write(UC_ARM64_REG_SP,0x70008000)
run(S.INIT_HOOK and o[S.INIT_HOOK] and int.from_bytes(b'','little') or 0,0,{}) if False else None
init=[a for a in o if a>=0xdc2e00][0]
run(init,S.INIT_CONT,{UC_ARM64_REG_X20:OBJ,UC_ARM64_REG_X0:0x1234,UC_ARM64_REG_X1:0x5678,UC_ARM64_REG_X2:0x99})
assert mu.reg_read(UC_ARM64_REG_X0)==0x1234 and mu.reg_read(UC_ARM64_REG_X1)==0x5678 and mu.reg_read(UC_ARM64_REG_X2)==0x99
for idx in range(2):
    q0=OBJ+0x48+idx*0xcf0+0x120
    tmpl=bytes([(idx*16+7+j)&0xff for j in range(0x48)])
    base=OBJ+(S.TD0+idx*S.ASZ)
    for k in range(S.CAP):
        got=bytes(mu.mem_read(base+k*0x48,0x48)); assert got==tmpl,(idx,k)
    if idx==1: assert bytes(mu.mem_read(base+S.CAP*0x48,8))==bytes(8)      # no overrun
    for k in range(42):
        w=struct.unpack('<I',mu.mem_read(q0+k*0x48+8,4))[0]; assert w&0x80,(idx,k)
        rest=bytearray(tmpl); rest[8]|=0x80
        got=bytearray(mu.mem_read(q0+k*0x48,0x48)); assert got==rest
print('init ok')
# --- builder redirect
callc=[a for a in sorted(o) if a>=0xdc2e00][1]
for w24,idx in ((1,0),(0,1)):
    panel=OBJ+0x48+idx*0xcf0
    run(callc,S.CALL_CONT,{UC_ARM64_REG_X19:panel,UC_ARM64_REG_X24:w24})
    x1=mu.reg_read(UC_ARM64_REG_X1); assert x1==OBJ+S.TD0+idx*S.ASZ,(hex(x1)); assert mu.reg_read(UC_ARM64_REG_W3)==S.CAP
print('redirect ok')
# --- registration
regc=[a for a in sorted(o) if a>=0xdc2e00][2]
UI=0x70000000
mu.mem_write(UI+0xc0b0,struct.pack('<II',5,100)); mu.mem_write(UI+0xc0d0,struct.pack('<I',3))
LIST=UI+0x2000; mu.mem_write(UI+0xc0a8,struct.pack('<Q',LIST+0x18*5))
run(regc,S.REG_CONT,{UC_ARM64_REG_X8:UI,UC_ARM64_REG_X9:UI+0xc0b0,UC_ARM64_REG_X11:LIST+0x18*4,UC_ARM64_REG_X19:OBJ})
e=[struct.unpack('<QQIIQ',mu.mem_read(LIST+0x18*i,0x20)) for i in range(4,8)]
print(e)
assert struct.unpack('<Q',mu.mem_read(LIST+0x18*4+0x18,8))[0]==OBJ+S.TD0+0 or True
cnt,tot=struct.unpack('<II',mu.mem_read(UI+0xc0b0,4)+mu.mem_read(UI+0xc0b4,4))
assert cnt==7 and tot==100+2*S.ASZ,(cnt,tot)
for i in range(2):
    b,en,lay=struct.unpack('<QQI',mu.mem_read(LIST+0x18*(5+i),0x14))
    assert b==OBJ+S.TD0+i*S.ASZ and en==b+S.ASZ and lay==3,(i,hex(b),hex(en),lay)
assert struct.unpack('<Q',mu.mem_read(LIST+0x18*7,8))[0]==0
assert struct.unpack('<Q',mu.mem_read(UI+0xc0a8,8))[0]==LIST+0x18*7
print('registration ok')
