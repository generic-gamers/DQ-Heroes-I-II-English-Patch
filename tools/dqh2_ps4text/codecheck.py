# Is the space that the patch uses for its own code really free? For every changed block: nothing outside may branch into it except to addresses that the patch
# itself serves, and no pointer may lead into it. A block counts as free only if also its first instruction cannot be reached from the code before it.
import build17 as b,struct
import sys,pickle
def ips(p):
    d=open(p,'rb').read(); i=5; o=[]
    while d[i:i+4]!=b'EEOF':
        a,n=struct.unpack_from('>IH',d,i); o.append((a-0x100,d[i+6:i+6+n])); i+=6+n
    return o
O=b.IMG; F=ips(sys.argv[1]) if len(sys.argv)>1 else b.final(); N=bytearray(O)
for a,x in F: N[a:a+len(x)]=x
sx=lambda v,n:v-((v>>(n-1))<<n)
def tgt(w,p):
    if w>>26 in(5,0x25): return p+4*sx(w&0x3ffffff,26)
    if w&0xff000010==0x54000000 or w&0x7e000000==0x34000000: return p+4*sx((w>>5)&0x7ffff,19)
    if w&0x7e000000==0x36000000: return p+4*sx((w>>5)&0x3fff,14)
END=0xdc2430; ch=bytearray(END//4)
for i in range(END//4): ch[i]=O[4*i:4*i+4]!=N[4*i:4*i+4]
# runs of changed code of 6 instructions or more
R=[]; i=0
while i<END//4:
    if ch[i]:
        j=i
        while j<END//4 and any(ch[j:j+4]): j+=1
        if j-i>=6: R.append((4*i,4*j))
        i=j
    else: i+=1
ow=struct.unpack_from('<%dI'%(END//4),O,0); inside=lambda t:next((r for r in R if r[0]<=t<r[1]),None); bad=0; J={}
for i,w in enumerate(ow):
    if ch[i]: continue                                     # an instruction of the original game that is still there
    t=tgt(w,4*i)
    if t is None: continue
    r=inside(t)
    if r and not r[0]<=4*i<r[1]: J.setdefault(r,[]).append((4*i,t))
P=[]
for k in range(0xdc3058,0xf5ea00,24):
    o,inf,a=struct.unpack_from('<QQq',N,k)
    if inf==0x403 and inside(a): P.append((hex(o),hex(a)))
for r in R:
    prev=struct.unpack_from('<I',O,r[0]-4)[0]; falls=not(prev in(0xd65f03c0,0xd503201f,0) or prev>>26==5 or prev&0xfffffc1f==0xd61f0000)
    print(hex(r[0]),hex(r[1]),'original code before runs into it' if falls else '','original jumps to:',sorted({(hex(p),hex(t)) for p,t in J.get(r,[])})[:60])
print('pointers',P)
