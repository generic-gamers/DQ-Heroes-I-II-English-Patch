import re,struct,bisect
from feat import pi,pidx,D2
K=[x[0] for x in pi]
def table(fn):
    k=pidx[fn]; R={}; mem={}; top=None
    for j in range(k,k+260):
        a,m,o=pi[j]
        mm=re.match(r'(xmm|ymm)(\d+), (xmm|ymm)word ptr \[rip ([+-]) (0x[0-9a-f]+)\]$',o)
        if m.startswith('vmovup') or m.startswith('vmovap'):
            if mm:
                n=16 if mm[1]=='xmm' else 32; t=pi[j+1][0]+(1 if mm[4]=='+' else -1)*int(mm[5],16)
                R[mm[2]]=b''.join(struct.pack('<I',D2.u32(t+4*i)) for i in range(n//4)); continue
            ms=re.match(r'(xmm|ymm)word ptr \[rbp - (0x[0-9a-f]+)\], (xmm|ymm)(\d+)$',o)
            if ms and ms[4] in R:
                off=-int(ms[2],16); b=R[ms[4]][:16 if ms[1]=='xmm' else 32]
                for i,c in enumerate(b): mem[off+i]=c
        md=re.match(r'dword ptr \[rbp - (0x[0-9a-f]+)\], (0x[0-9a-f]+)$',o)
        if m=='mov' and md:
            for i,c in enumerate(struct.pack('<I',int(md[2],16))): mem[-int(md[1],16)+i]=c
        me=re.match(r'xmm\d+, xmmword ptr \[rbp \+ r\w+(?:\*\d)? - (0x[0-9a-f]+)\]$',o)
        if me: top=-int(me[1],16); break
        if m=='ret': break
    def rect(i):
        o=top+16*i; b=bytes(mem.get(o+k,0xff) for k in range(16)); return [round(x,2) for x in struct.unpack('<4f',b)]
    return top,rect
if __name__=='__main__':
    for n,f,i in (('A',0x8fb170,0x1d),('B',0x8fb170,0xc),('C',0xa4a740,0x2a),('D',0xa8e630,6)):
        t,r=table(f); print(n,hex(t) if t else t, r(i) if t else '')
