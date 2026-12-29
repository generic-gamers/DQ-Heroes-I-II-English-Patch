import sys,struct,re,pickle,capstone,bisect
sys.path.insert(0,'/tmp/w')
M=open('/tmp/w/pt/main_upd.bin','rb').read()
C=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM); C.skipdata=True
import numpy as np
a=np.frombuffer(M[:0xdc2440],dtype='<u4').astype(np.int64)
def callers(t):
    m=((a>>26)==0x25); i=np.where(m)[0]; o=a[i]&0x3ffffff; o=np.where(o&0x2000000,o-0x4000000,o)
    return [int(x)*4 for x in i[(i+o)*4==t]]
f32=lambda v: struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0]
def swconsts(ca,n=48):
    S=set(); regs={}
    for i in C.disasm(M[ca-4*n:ca],ca-4*n):
        o=i.op_str
        if i.mnemonic in('mov','movz') and re.match(r'w\d+, #0x[0-9a-f]+$',o):
            v=int(o.split('#')[1],16)
            if v>=0x10000: regs['x'+o.split(',')[0][1:]] if 0 else None; regs[o.split(',')[0]]=v; S.add(round(f32(v),2))
        elif i.mnemonic=='movk' and 'lsl #16' in o:
            r=o.split(',')[0]; v=(regs.get(r,0)&0xffff)|int(o.split('#')[1].split(',')[0],16)<<16; regs[r]=v; S.add(round(f32(v),2))
        elif i.mnemonic=='fmov' and '#' in o:
            S.add(round(float(o.split('#')[1]),2))
        elif i.mnemonic=='adrp': regs[o.split(',')[0]]=int(o.split('#')[1],16)
        elif i.mnemonic in('ldr','ldur') and re.match(r'[sdq]\d+, \[x\d+(, #-?0x[0-9a-f]+)?\]$',o) and o.split('[')[1].split(',')[0].rstrip(']') in regs:
            r=o.split('[')[1].split(',')[0].rstrip(']'); off=int(o.split('#')[1].rstrip(']'),16) if '#' in o else 0; t=regs[r]+off; n={'s':1,'d':2,'q':4}[o[0]]
            if 0<=t<len(M)-16:
                for k in range(n): S.add(round(f32(struct.unpack_from('<I',M,t+4*k)[0]),2))
        elif i.mnemonic=='ldr' and re.match(r's\d+, #0x',o):
            t=int(o.split('#')[1],16); S.add(round(f32(struct.unpack_from('<I',M,t)[0]),2))
    return S
SW=callers(0x158db4)+callers(0x14d3d0)
print('switch builder calls',len(SW))
from ps41 import T
I=pickle.load(open('/tmp/w/d1ps4_ins.pkl','rb')); idx={x[0]:k for k,x in enumerate(I)}
def ps4consts(ca,n=45):
    k=idx[ca]; S=set()
    for j in range(k-n,k):
        ad,s,m,o=I[j]; mm=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
        if mm:
            t=ad+s+int(mm.group(2),16)*(1 if mm.group(1)=='+' else -1)
            if 0<=t<len(T)-4: S.add(round(struct.unpack('<f',T[t:t+4])[0],2))
        mm=re.search(r'\], (0x[0-9a-f]{7,8})$',o)
        if mm: S.add(round(f32(int(mm.group(1),16)),2))
    return S
SWC={c:swconsts(c) for c in SW}
pickle.dump((SW,SWC),open('/tmp/w/d1sw_consts.pkl','wb'))
R=pickle.load(open('/tmp/w/d1ps4_wrapw.pkl','rb'))
tab=set(int(x,16)-4 for x in re.findall(r'S\((0x[0-9a-f]+), *\d+\)',open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/namefmt/wrap1.c').read().split('maxw[]')[0]))
seen=set()
for f,fa,cs,w,sp,_ in R:
    for c in cs:
        if c in seen: continue
        seen.add(c)
        P=ps4consts(c)-{0.0,1.0}
        sc=sorted(((len(P&(SWC[s]-{0.0,1.0}))/max(1,len(P|(SWC[s]-{0.0,1.0}))),s) for s in SW),reverse=True)[:3]
        print(hex(c),'w',w,'P',sorted(P)[:10],'->',[(round(x,2),hex(s),'TAB' if s in tab else '') for x,s in sc])
