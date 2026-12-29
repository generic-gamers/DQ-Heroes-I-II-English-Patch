# whole new program image: rate label, notice measuring thunk, vocation branch
import sys,struct; sys.path[:0]=['/tmp/w/sub','/tmp/w']
import pf; from unicorn.arm64_const import *
pf.img=open('/tmp/w/sub/main_new.bin','rb').read(); m=pf.mk()
import subprocess
S={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output(['llvm-nm','/tmp/namefmt/namefmt.elf']).decode().splitlines()}
# rate: stub gettext1 result through a fake text table
T=0x50000000; m.mem_map(T,0x100000); s=b'%d%% completed\0'; rs=4; n=4501
x=bytearray(b'XL\x13\0\0\0\x01\0')+struct.pack('<HHI',n,rs,0x14)+b'\0\0\0\0'; hs=0x14; x+=struct.pack('<I',n*rs)*n+s
m.mem_write(T+0x1000,bytes(x)); m.mem_write(T,b'\x01'); m.mem_write(T+0x38+8,struct.pack('<Q',T+0x1000)); m.mem_write(0x183d700,struct.pack('<Q',T))
for v in (0,7,57,100,130,-5):
    m.reg_write(UC_ARM64_REG_W20,v&0xffffffff); m.reg_write(UC_ARM64_REG_X0,0xbb9); m.reg_write(UC_ARM64_REG_SP,0x400f0000); m.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    m.emu_start(S['rate'],0x7ffff000,count=200000); a=m.reg_read(UC_ARM64_REG_X0); print('rate',v,bytes(m.mem_read(a,24)).split(b'\0')[0],'sp ok',m.reg_read(UC_ARM64_REG_SP)==0x400f0000)
# meas: registers kept, ordinary text untouched
for t in (b'Frozen!\0',b'\x02!Now \x0420 x\0'):
    m.mem_write(T+0x90000,t); reg={UC_ARM64_REG_X0:0x111,UC_ARM64_REG_X2:0x222,UC_ARM64_REG_X3:0x333,UC_ARM64_REG_X4:0x444,UC_ARM64_REG_S0:0x3f800000,UC_ARM64_REG_S1:0x40000000}
    if t[0]==2: t=b'\x02!Fine\0'; m.mem_write(T+0x90000,t)
    for r,v in reg.items(): m.reg_write(r,v)
    m.reg_write(UC_ARM64_REG_X22,T+0x90000); m.reg_write(UC_ARM64_REG_LR,0x7ffff000); m.emu_start(S['meas'],0x7ffff000,count=100000)
    a=m.reg_read(UC_ARM64_REG_X1); print('meas',t,'->',bytes(m.mem_read(a,20)).split(b'\0')[0],'registers kept',all(m.reg_read(r)==v for r,v in reg.items()))
print('message 442 goes to',hex(0x1041db8+struct.unpack('<i',m.mem_read(0x1041db8+28,4))[0]))
