import sys; sys.path.insert(0,'/tmp/w')
from sym import *
from sw import dis
import re,capstone
byaddr={}
for s,v,z,sh in S:
    if v: byaddr.setdefault(v,s)
# plt stubs: adrp x16; ldr x17,[x16,#]; add; br
pl={}
import struct
def pltname(a):
    if a in pl: return pl[a]
    i=struct.unpack_from('<4I',d,a); r=None
    if (i[0]&0x9f00001f)==0x90000010 and (i[1]&0xffc003ff)==0xf9400211:
        imm=((i[0]>>29)&3)|(((i[0]>>5)&0x7ffff)<<2); 
        if imm>>20: imm-=1<<21
        g=(a&~0xfff)+(imm<<12)+(((i[1]>>10)&0xfff)*8); r=plt.get(g)
    pl[a]=r; return r
def show(a,b):
    ad={}
    for l in dis(a,b-a):
        m=re.search(r'(?:bl|b) #0x([0-9a-f]+)$',l); x=''
        if m:
            t=int(m[1],16); n=byaddr.get(t) or pltname(t); x='   ; '+n if n else ''
        m=re.search(r'adrp (x\d+), #0x([0-9a-f]+)',l)
        if m: ad[m[1]]=int(m[2],16)
        m=re.search(r'add x\d+, (x\d+), #0x([0-9a-f]+)',l)
        if m and m[1] in ad:
            t=ad[m[1]]+int(m[2],16); s=d[t:t+60].split(b'\0')[0]
            x='   ; ='+hex(t)+(' "'+s.decode('latin1')+'"' if len(s)>3 and all(31<c<127 for c in s) else '')
        print(l+x)
if __name__=='__main__': show(int(sys.argv[1],16),int(sys.argv[2],16))
