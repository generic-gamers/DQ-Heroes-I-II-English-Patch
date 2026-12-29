import struct,pickle,sys
from unicorn import *
from unicorn.arm64_const import *
IMG='/home/claude/w/pt/main_upd.bin'
def make(img_path=None, patches=None):
    img_path=img_path or IMG
    img=bytearray(open(img_path,'rb').read())
    for off,b in (patches or {}).items(): img[off:off+len(b)]=b
    mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    SZ=0x2400000
    mu.mem_map(0,SZ)
    mu.mem_write(0,bytes(img))
    R=pickle.load(open('/home/claude/w/pt/rela.pkl','rb')); S=pickle.load(open('/home/claude/w/pt/symrel.pkl','rb')); syms=pickle.load(open('/home/claude/w/pt/syms.pkl','rb'))
    # RELATIVE relocs: R maps addend->[(off,type,sym)]
    n=0
    for add,lst in R.items():
        for off,t,s in lst:
            if s==0 and t==0x403:
                mu.mem_write(off,struct.pack('<Q',add)); n+=1
    for name,offs in S.items():
        if name in syms and syms[name][0]:
            for o in offs: mu.mem_write(o,struct.pack('<Q',syms[name][0]))
    mu.mem_map(0x30000000,0x100000); mu.mem_map(0x40000000,0x100000)
    return mu
