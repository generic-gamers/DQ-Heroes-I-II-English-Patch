import re,struct,sys
sys.path.insert(0,'/tmp/w')
from feat import pi,D2
import bisect
A=[x[0] for x in pi]
SZ=0x8ad1f0
def ripf(i):
    x=pi[i]; m=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',x[2])
    if not m: return None
    t=A[i+1]+int(m.group(2),16)*(1 if m.group(1)=='+' else -1)
    try: return round(struct.unpack('<f',struct.pack('<I',D2.u32(t)))[0],3)
    except Exception: return None
def ps(call):
    i=bisect.bisect_left(A,call)
    j=i
    while not(pi[j][1]=='push' and pi[j][2]=='rbp') : j-=1
    R={};X={};Z={};cur=None
    for k in range(j,i):
        a,m,o=pi[k][:3]; p=o.split(', ')
        if m=='lea' and 'rbp -' in o: R[p[0]]=p[1]
        elif m=='mov' and len(p)==2 and re.match(r'r[a-z0-9]+$',p[0]): R[p[0]]=R.get(p[1])
        elif m=='vmovss' and p[0].startswith('xmm'): X[p[0]]=ripf(k)
        elif m=='vmovaps': X[p[0]]=X.get(p[1])
        elif m=='call':
            t=int(o,16) if o.startswith('0x') else 0
            if t==0x8ab8a0: Z[R.get('rdi')]=X.get('xmm0')
            elif t==0x8a8840: cur=Z.get(R.get('rdx'),'?')
    return cur
import sz as S0,a64
def sw(call):
    s=a64.fstart(call); W={};S={};P={};X={};Z={};cur=None
    for i in S0.C.disasm(S0.img[s:call],s):
        o=i.op_str;m=i.mnemonic;p=o.split(', ')
        if m=='adrp': P[p[0]]=int(p[1][1:],16)
        elif m=='mov' and '#' in o and p[0][0]=='w': W[p[0]]=int(p[1][1:],0)&0xffffffff
        elif m=='mov' and '#' in o and p[0][0]=='x': X[p[0]]=int(p[1][1:],0)&(1<<64)-1
        elif m=='mov' and p[0][0]=='x' and len(p)==2: X[p[0]]=X.get(p[1]) if p[1]!='sp' else ('sp',0)
        elif m=='movk' and p[0][0]=='x' and isinstance(X.get(p[0]),int):
            sh=int(p[2].split('#')[1]) if len(p)>2 else 0; X[p[0]]=X[p[0]]&~(0xffff<<sh)|int(p[1][1:],16)<<sh
        elif m in('add','sub') and p[1] in('sp','x29') and '#' in o: X[p[0]]=(p[1],o.split('#')[1]+m)
        elif m=='fmov' and p[0][0]=='s' and '#' in o: S[p[0]]=float(p[1][1:])
        elif m=='fmov' and p[1]=='wzr': S[p[0]]=0
        elif m=='ldr' and p[0][0]=='s':
            k=re.match(r's\d+, \[(x\d+), #(0x[0-9a-f]+)\]',o); S[p[0]]=round(S0.fl(S0.f32(P[k.group(1)]+int(k.group(2),16))),3) if k and k.group(1) in P else None
        elif m in('str','stur') and ('[sp' in o or '[x29' in o) and p[0][0]=='x' and isinstance(X.get(p[0]),int):
            k=re.search(r'\[(sp|x29)(?:, #(-?0x[0-9a-f]+|-?\d+))?\]',o); of=k.group(2) or '0'; Z[(k.group(1),(of[1:]+'sub') if of[0]=='-' else of+'add')]=round(S0.fl(X[p[0]]&0xffffffff),3)
        elif m=='bl':
            t=int(o[1:],16)
            if t==0x8b2974: Z[X.get('x0')]=S.get('s0')
            elif t==0x8af8b0: cur=Z.get(X.get('x2'),'?')
    return cur
if __name__=='__main__':
    n=0
    for l in open('/tmp/w/port/tab.c'):
        m=re.search(r'S\((0x[0-9a-f]+),(\d+),\d+\),\s+/\* (?:PS4 )?(0x[0-9a-f]+)',l)
        if m:
            a,b=int(m.group(1),16)-4,int(m.group(3),16); 
            k=bisect.bisect_left(A,b); 
            b=b if A[k]==b and pi[k][1]=='call' else A[k-1]
            x,y=sw(a),ps(b); print(hex(a),hex(b),m.group(2),'SW',x,'PS4',y,'<<<' if x!=y else '')
