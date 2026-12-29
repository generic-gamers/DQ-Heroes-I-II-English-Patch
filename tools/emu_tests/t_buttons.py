"""Unicorn test of dqh2_slots stage 3 (button guide label arrays): lazy fill, x1 redirects, registration."""
import sys,os,struct
os.environ['DQH_S4']='1'; os.environ['DQH_S5']='1'
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from unicorn import *; from unicorn.arm64_const import *
import dqh2_slots as S
o=S.build()
mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
mu.mem_map(0,0xe00000+0x10000)
for a,b in o.items(): mu.mem_write(a,b)
OBJ=0x30000000; mu.mem_map(OBJ,0x100000); mu.mem_map(0x70000000,0x10000)
VT=0xaabbccdd11223344
old=OBJ+S.B_OLD
for k in range(15):
    q=bytearray(bytes([(5*k+j)&0xff for j in range(0x48)])); q[0:8]=struct.pack('<Q',VT+k); mu.mem_write(old+k*0x48,bytes(q))
caves=sorted(a for a in o if S.CAVE3<=a<0xdc2e00)
k1,k2,k3,k4=caves
mu.reg_write(UC_ARM64_REG_X20,OBJ); mu.emu_start(k1,0xaa01ec,count=5000)
assert mu.reg_read(UC_ARM64_REG_X1)==OBJ+S.B_ARR[0]
tmpl=bytes(mu.mem_read(old,0x48))
for i in range(3*S.B_CAP): assert bytes(mu.mem_read(OBJ+S.B_ARR[0]+i*0x48,0x48))==tmpl,i
assert bytes(mu.mem_read(OBJ+S.OBJ_NEW3,0x20))==bytes(0x20),'overrun'
mu.emu_start(k2,0xaa02b8,count=100); assert mu.reg_read(UC_ARM64_REG_X1)==OBJ+S.B_ARR[1]
mu.emu_start(k3,0xaa0444,count=100); assert mu.reg_read(UC_ARM64_REG_X1)==OBJ+S.B_ARR[2]
print('fill / redirects ok')
UI=0x70000000
mu.mem_write(UI+0xc0b0,struct.pack('<II',5,100)); mu.mem_write(UI+0xc0d0,struct.pack('<I',3))
LIST=UI+0x2000; mu.mem_write(UI+0xc0a8,struct.pack('<Q',LIST+0x18*5))
for r,v in {UC_ARM64_REG_X8:UI,UC_ARM64_REG_X9:0xc0b4,UC_ARM64_REG_X11:LIST+0x18*4,UC_ARM64_REG_X20:OBJ}.items(): mu.reg_write(r,v)
mu.emu_start(k4,0xaa04d0,count=5000)
b,e,lay=struct.unpack('<QQI',mu.mem_read(LIST+0x18*5,0x14))
assert b==OBJ+S.B_ARR[0] and e==b+3*S.B_ASZ and lay==3,(hex(b),hex(e),lay)
cnt,tot=struct.unpack('<II',mu.mem_read(UI+0xc0b0,4)+mu.mem_read(UI+0xc0b4,4))
assert cnt==6 and tot==100+3*S.B_ASZ,(cnt,tot)
assert struct.unpack('<Q',mu.mem_read(UI+0xc0a8,8))[0]==LIST+0x18*6 and struct.unpack('<Q',mu.mem_read(LIST+0x18*6,8))[0]==0
print('registration ok')
