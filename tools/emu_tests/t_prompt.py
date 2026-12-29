"""Unicorn test of dqh2_slots stage 2 (name-prompt heading arrays): marker, instance selection, lazy fill, draw-list begin."""
import sys,os,struct
os.environ['DQH_S4']='1'
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from unicorn import *; from unicorn.arm64_const import *
import dqh2_slots as S
o=S.build()
mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
mu.mem_map(0,0xe00000+0x10000)
for a,b in o.items(): mu.mem_write(a,b)
mu.mem_write(0x7b9900,struct.pack('<I',0xd65f03c0))
OBJ=0x30000000; mu.mem_map(OBJ,0x100000); mu.mem_map(0x70000000,0x10000)
mu.reg_write(UC_ARM64_REG_SP,0x70008000)
# init: marker
init=S.CAVE
mu.emu_start(init,S.INIT_CONT,count=1000) if False else None
mu.reg_write(UC_ARM64_REG_X20,OBJ); mu.emu_start(init,S.INIT_CONT,count=2000)
assert struct.unpack('<I',mu.mem_read(OBJ+S.P_HDR,4))[0]==S.P_MAGIC
print('marker ok')
VT=0x1122334455667788
for inst,sub,new in (('A',S.SUB_A,S.P_ARR_A),('B',S.SUB_B,S.P_ARR_B)):
    mu.mem_write(OBJ+S.P_HDR,struct.pack('<I',S.P_MAGIC))
    old=OBJ+sub+S.P_OLD
    for k in range(20):
        q=bytearray(bytes([(7*k+j)&0xff for j in range(0x48)])); q[0:8]=struct.pack('<Q',VT+k*0x100); mu.mem_write(old+k*0x48,bytes(q))
    mu.mem_write(OBJ+new,bytes(S.P_ASZ))
    for cave,stop in ((S.CAVE2,0xaa7a88),):
        mu.reg_write(UC_ARM64_REG_X19,OBJ+sub); mu.emu_start(cave,stop,count=5000)
        x1=mu.reg_read(UC_ARM64_REG_X1); assert x1==OBJ+new,(inst,hex(x1)); assert mu.reg_read(UC_ARM64_REG_W3)==S.P_CAP
    tmpl=bytes(mu.mem_read(old,0x48)); assert struct.unpack('<Q',tmpl[:8])[0]==VT
    for k in range(S.P_CAP): assert bytes(mu.mem_read(OBJ+new+k*0x48,0x48))==tmpl,(inst,k)
    nxt=bytes(mu.mem_read(OBJ+new+S.P_ASZ,4)); assert (nxt==struct.pack('<I',S.P_MAGIC)) if inst=='A' else nxt==bytes(4),'overrun'
    # registration cave computes the same begin
    regc=[a for a in sorted(o) if S.CAVE2<a<0xdc2c00][0]
    mu.reg_write(UC_ARM64_REG_X19,OBJ+sub); mu.emu_start(regc,0xa75adc,count=5000)
    assert mu.reg_read(UC_ARM64_REG_X12)==OBJ+new,inst
print('instance select / fill / registration begin ok')
