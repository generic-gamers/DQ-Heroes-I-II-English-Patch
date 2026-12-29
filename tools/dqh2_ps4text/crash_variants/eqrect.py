import struct,random
from unicorn import *; from unicorn.arm64_const import *
I=open('/home/claude/w/pt/main_upd.bin','rb').read(); d=open('/tmp/w/iso/cur.ips','rb').read(); N=bytearray(I); i=5
while d[i:i+4]!=b'EEOF':
    o=struct.unpack('>I',d[i:i+4])[0]-0x100; n=struct.unpack('>H',d[i+4:i+6])[0]; i+=6; N[o:o+n]=d[i:i+n]; i+=n
def mk(img):
    mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM); mu.mem_map(0xbb6000,0x2000); mu.mem_write(0xbb6000,bytes(img[0xbb6000:0xbb8000])); mu.mem_map(0x10000000,0x200000); mu.W=0
    def w(uc,a,ad,sz,v,u):
        if ad>=0x10100000: mu.W+=1
    mu.hook_add(UC_HOOK_MEM_WRITE,w); return mu
A,B=mk(I),mk(N); bad=0
for t in range(3000):
    ctx=bytearray(random.randbytes(0x3400)); verts=random.choice([0,4,random.randrange(0,2000)*4,65532]); idx=random.randrange(0,900)*6
    struct.pack_into('<Q',ctx,0x2918,0x10100000+random.randrange(0,500)*24); struct.pack_into('<Q',ctx,0x2920,0x101a0000+random.randrange(0,500)*2)
    struct.pack_into('<IIIII',ctx,0x2948,0x20000,0x20000,verts%0x10000,idx,3)
    if verts==65532: struct.pack_into('<I',ctx,0x2950,65532%49152)
    P=random.randbytes(0x20); UV=random.randbytes(0x20); C=random.randbytes(0x10); z=random.getrandbits(32); R=[]
    for mu in (A,B):
        mu.mem_write(0x10000000,bytes(ctx)); mu.mem_write(0x10010000,P); mu.mem_write(0x10011000,UV); mu.mem_write(0x10012000,C); mu.mem_write(0x10100000,b'\0'*0x100000)
        for r,v in ((UC_ARM64_REG_X0,0x10000000),(UC_ARM64_REG_X1,0x10010000),(UC_ARM64_REG_X2,0x10011000),(UC_ARM64_REG_X3,0x10012000),(UC_ARM64_REG_SP,0x10080000),(UC_ARM64_REG_LR,0xbb7ff0),(UC_ARM64_REG_S0,z)): mu.reg_write(r,v)
        S=[(UC_ARM64_REG_X19+k,0x100+k) for k in range(6)]; 
        for r,v in S: mu.reg_write(r,v)
        mu.reg_write(UC_ARM64_REG_D8,0x1234567890)
        mu.emu_start(0xbb6d90,0xbb7ff0); assert all(mu.reg_read(r)==v for r,v in S) and mu.reg_read(UC_ARM64_REG_D8)==0x1234567890 and mu.reg_read(UC_ARM64_REG_SP)==0x10080000
        R.append(bytes(mu.mem_read(0x10100000,0x100000))+bytes(mu.mem_read(0x10000000,0x3400)))
    bad+=R[0]!=R[1]
print('different results:',bad,'of 3000; writes to the ring per rectangle: old',A.W/3000,'new',B.W/3000)
