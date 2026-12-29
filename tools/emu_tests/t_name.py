"""Unicorn test of dqh2_slots stage 2b (hero-name quads relocated out of the side-cell array): fill, builder x1, placeholder base, registration begin."""
import sys,os,struct
os.environ['DQH_S4']='1'; os.environ['DQH_S6']='1'
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from unicorn import *; from unicorn.arm64_const import *
import dqh2_slots as S
o=S.build()
mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
mu.mem_map(0,0xe00000+0x10000)
for a,b in o.items(): mu.mem_write(a,b)
mu.mem_write(0x7b9900,struct.pack('<I',0xd65f03c0))
OBJ=0x30000000; mu.mem_map(OBJ,0x100000); mu.mem_map(0x70000000,0x10000)
SP=0x70008000; mu.reg_write(UC_ARM64_REG_SP,SP)
mu.reg_write(UC_ARM64_REG_X20,OBJ); mu.emu_start(S.CAVE,S.INIT_CONT,count=2000)
HV=0x1122334455667788; NV=0x99aabbccddeeff00
def cave_at(hook): # target of the branch patched at hook
    w=struct.unpack('<I',o[hook])[0]; imm=w&0x3ffffff
    if imm&0x2000000: imm-=0x4000000
    return hook+imm*4
for inst,sub,new in (('A',S.SUB_A,S.P_ARR_A),('B',S.SUB_B,S.P_ARR_B)):
    mu.mem_write(OBJ+S.P_HDR,struct.pack('<I',S.P_MAGIC))
    for k in range(20):
        q=bytearray(bytes([(3*k+j)&0xff for j in range(0x48)])); q[0:8]=struct.pack('<Q',HV); mu.mem_write(OBJ+sub+S.P_OLD+k*0x48,bytes(q))
    for k in range(7):
        q=bytearray(bytes([(5*k+j+1)&0xff for j in range(0x48)])); q[0:8]=struct.pack('<Q',NV); mu.mem_write(OBJ+sub+S.N_OLD+k*0x48,bytes(q))
    mu.mem_write(OBJ+new,bytes(S.P_ASZ))
    mu.reg_write(UC_ARM64_REG_SP,SP); mu.reg_write(UC_ARM64_REG_X19,OBJ+sub); mu.emu_start(S.CAVE2,0xaa7a88,count=8000)
    assert mu.reg_read(UC_ARM64_REG_X1)==OBJ+new
    for k in range(S.P_CAP): assert bytes(mu.mem_read(OBJ+new+k*0x48,0x48))==bytes(mu.mem_read(OBJ+sub+S.P_OLD,0x48)),(inst,'h',k)
    for k in range(7): assert bytes(mu.mem_read(OBJ+new+S.P_HSZ+k*0x48,0x48))==bytes(mu.mem_read(OBJ+sub+S.N_OLD,0x48)),(inst,'n',k)
    assert struct.unpack('<Q',mu.mem_read(OBJ+new+S.P_HSZ,8))[0]==NV
    nxt=bytes(mu.mem_read(OBJ+new+S.P_ASZ,4)); assert (nxt==struct.pack('<I',S.P_MAGIC)) if inst=='A' else nxt==bytes(4),'overrun'
    want=OBJ+new+S.P_HSZ
    # name builder hook: x9 = obj (sub-object), result x1
    mu.reg_write(UC_ARM64_REG_X9,OBJ+sub); mu.emu_start(cave_at(0xaa7f10),0xaa7f14,count=8000)
    assert mu.reg_read(UC_ARM64_REG_X1)==want,(inst,hex(mu.reg_read(UC_ARM64_REG_X1)))
    # placeholders: x8 = obj + 3*0x48, [sp+8] = obj
    mu.reg_write(UC_ARM64_REG_SP,SP); mu.mem_write(SP+8,struct.pack('<Q',OBJ+sub)); mu.reg_write(UC_ARM64_REG_X8,OBJ+sub+3*0x48)
    mu.emu_start(cave_at(0xaa807c),0xaa8080,count=8000)
    assert mu.reg_read(UC_ARM64_REG_X22)==want+3*0x48,(inst,hex(mu.reg_read(UC_ARM64_REG_X22)))
    assert mu.reg_read(UC_ARM64_REG_SP)==SP
    # registration: x19 = obj, x12 must be preserved, x14 = begin
    mu.reg_write(UC_ARM64_REG_X19,OBJ+sub); mu.reg_write(UC_ARM64_REG_X12,0xabcdef0123); mu.emu_start(cave_at(0xa75c50),0xa75c54,count=8000)
    assert mu.reg_read(UC_ARM64_REG_X14)==want and mu.reg_read(UC_ARM64_REG_X12)==0xabcdef0123 and mu.reg_read(UC_ARM64_REG_SP)==SP,inst
print('name relocation ok: fill / builder x1 / placeholders / registration begin (instances A and B)')
