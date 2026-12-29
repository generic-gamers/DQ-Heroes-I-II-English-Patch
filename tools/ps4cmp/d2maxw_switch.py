import struct,re
from capstone import *
im=open('/tmp/w/main32.bin','rb').read(); cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
def dis(a):
    try: return next(cs.disasm(im[a:a+4],a))
    except StopIteration: return None
def f(a): return round(struct.unpack_from('<f',im,a)[0],2)
S=[]
for a in range(0x890000,0xb80000,4):
    w=struct.unpack_from('<I',im,a)[0]
    if w>>26 in(5,0x25):
        o=w&0x3ffffff; o-=(1<<26) if o>>25 else 0
        if a+o*4 in(0x8af9dc,0x8b5eb0,0x8c1080): S.append((a,a+o*4))
R=[]
for a,t in S:
    v='?';cap=None
    for b in range(a-4,a-200,-4):
        i=dis(b)
        if not i: continue
        ops=i.op_str
        if cap is None and re.match(r'w3, ',ops): cap=i.mnemonic+' '+ops
        if v=='?':
            if re.match(r'(s0|v0\.16b|d0), ',ops):
                src=ops.split(', ')[1]
                if i.mnemonic=='fmov': v=0 if src=='wzr' else ops
                elif i.mnemonic=='mov': v='reg '+src
                else: v=i.mnemonic+' '+ops
        if i.mnemonic in('ret',): break
    R.append((a,t,v,cap))
non=[r for r in R if r[2]!=0]
import collections
print(len(R),'Switch calls; not plain zero:',len(non)); 
for r in non: print(hex(r[0]),r[2],'|',r[3])
