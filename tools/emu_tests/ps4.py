import struct, capstone
class Img:
    def __init__(s,path,seg_off,base=0x400000):
        d=open(path,'rb').read(); s.d=d; s.o=seg_off; s.base=base
    def off(s,va): return va-s.base+s.o
    def va(s,off): return off-s.o+s.base
    def rd(s,va,n): o=s.off(va); return s.d[o:o+n]
    def u32(s,va): return struct.unpack('<I',s.rd(va,4))[0]
    def u64(s,va): return struct.unpack('<Q',s.rd(va,8))[0]
D2=Img('/mnt/user-data/uploads/DQ Heroes I+II/DQ Heroes II (PS4) (USA)/CUSA06740/eboot.bin',0x8390)
D1=Img('/mnt/user-data/uploads/DQ Heroes I+II/DQ Heroes (PS4) (USA)/CUSA02769/eboot.bin',0x7c90)
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64); cs.detail=False
def dis(img,va,n,stop_ret=False):
    out=[]
    for i in cs.disasm(img.rd(va,n),va):
        out.append(f"{i.address:x}: {i.mnemonic} {i.op_str}")
        if stop_ret and i.mnemonic=='ret': break
    return out
