import sys,struct,re; sys.path.insert(0,'/tmp/w/sub'); from fd import *
import a64
fl=lambda v: struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0]
def f32(a): return struct.unpack_from('<I',img,a)[0] if a+4<=len(img) else 0
R=re.compile(r'\[x\d+, #0x2f(68|6c|70|74|78|7c|80)\]')
from capstone.arm64 import *
def scan(a,b,regs0=None):
    W={}; S={}; P={}; out=[]
    for i in C.disasm(img[a:b],a):
        o=i.op_str; m=i.mnemonic; p=o.split(', ')
        if m=='adrp': P[p[0]]=int(p[1][1:],16)
        elif m=='mov' and '#' in o and p[0][0]=='w': W[p[0]]=int(p[1][1:],0)
        elif m=='mov' and '#' in o and p[0][0]=='x': W['w'+p[0][1:]]=int(p[1][1:],0)&0xffffffff
        elif m in('add','sub') and p[0][0]=='w' and p[1] in W and p[2].startswith('#'):
            v=int(p[2][1:],0)<<(12 if 'lsl #12' in o else 0); W[p[0]]=W[p[1]]+(v if m=='add' else -v)
        elif m=='movk' and p[0] in W:
            sh=int(p[2].split('#')[1]) if len(p)>2 else 0; W[p[0]]=W[p[0]]&~(0xffff<<sh)|int(p[1][1:],16)<<sh
        elif m=='ldr' and p[0][0]=='s':
            k=re.match(r's\d+, \[(x\d+), #(0x[0-9a-f]+)\]',o)
            S[p[0]]=f32(P[k.group(1)]+int(k.group(2),16)) if k and k.group(1) in P else None
        k=re.match(r'(st[rp]\w*) (.*)',m+' '+o)
        q=R.search(o)
        if q and m.startswith('st'):
            v=p[0]; g=lambda r: ('%g'%fl(W[r]) if r in W else '%g'%fl(S[r]) if S.get(r) is not None else '0' if r in('wzr','xzr') else r)
            out.append((hex(i.address),m,q.group(0),[g(x) for x in p[:-2 if m=='str' else -2]],o))
    return out
seen=set()
if __name__=='__main__':
    # addresses with such stores
    H=[]
    for i in C.disasm(img[0x1a0000:0x2a0000],0x1a0000):
        if i.mnemonic.startswith('st') and re.search(r'\[x\d+, #0x2f7[04]\]|\[x\d+, #0x2f6[8c]\]',i.op_str): H.append(i.address)
    for h in H:
        s=a64.fstart(h)
        if s in seen: continue
        seen.add(s); print(hex(s),a64.callers(s)[:3])
        for x in scan(s,max(k for k in H if a64.fstart(k)==s)+0x40): print('   ',x)
