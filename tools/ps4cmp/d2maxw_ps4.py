import sys; sys.path.insert(0,'/tmp/w')
from feat import pi,D2
import re,struct,bisect,pickle
from capstone import *
A=[x[0] for x in pi]
f2=lambda u: round(struct.unpack('<f',struct.pack('<I',u&0xffffffff))[0],2)
def xmm0(i):
    for k in range(i-1,i-120,-1):
        a,m,o=pi[k]
        if m in('call',): return 'after call '+o
        if re.match(r'xmm0(,|$)',o):
            if 'xor' in m: return 0
            g=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
            if g: 
                v=f2(D2.u32(A[k+1]+int(g.group(2),16)*(1 if g.group(1)=='+' else -1)))
                return v if m=='vmovss' else f'{m} {v}'
            return m+' '+o
        if re.match(r'\[?rbp',o) and m=='push': return 'fn start'
    return '?'
P=[]
for i,(a,m,o) in enumerate(pi):
    if m in('call','jmp') and o in('0x8a8970','0x8bb620','0x8b0710','0x8b1640'):
        cap=None
        for k in range(i-1,i-60,-1):
            g=re.match(r'ecx, (0x[0-9a-f]+|\d+)$',pi[k][2])
            if pi[k][1]=='mov' and g: cap=int(g.group(1),0); break
        P.append((a,o,xmm0(i),cap))
non=[p for p in P if p[2]!=0]
print(len(P),'PS4 calls; not zero:',len(non))
for p in non: print(hex(p[0]),p[1],p[2],'cap',p[3])
