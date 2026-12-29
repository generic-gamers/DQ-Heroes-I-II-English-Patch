from d2sz import *
def fl(v): return round(struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0],3)
def ps2(call):
    i=bisect.bisect_left(A,call); j=i
    while not(pi[j][1]=='push' and pi[j][2]=='rbp') : j-=1
    X={};out=[];Q={}
    for k in range(j,i):
        a,m,o=pi[k][:3]; p=o.split(', ')
        if m=='movabs': Q[p[0]]=int(p[1],16)
        elif m=='mov' and len(p)==2 and re.match(r'e[a-z]+$|r\d+d$',p[0]) and p[1].startswith('0x'): Q[{'e':'r'+p[0][1:]}.get(p[0][0],p[0][:-1])]=int(p[1],16)
        elif m=='mov' and re.match(r'r[a-z0-9]+$',p[0]) and len(p)==2: Q[p[0]]=Q.get(p[1])
        elif m in('vmovss','vmovsd','vmovq','vmovaps') and p[0].startswith('xmm'): X[p[0]]=ripf(k) if 'rip' in o else X.get(p[1])
        if re.search(r'\+ 0x288(dc|e0|e4)\]',p[0]):
            s=p[-1]; v=fl(int(s,16)) if s.startswith('0x') else fl(Q[s]) if Q.get(s) else X.get(s,s); out.append((p[0][-9:-1],v))
    return out[-4:]
def sw2(call):
    s=a64.fstart(call); W={};X={};S={};P={};out=[];OFF={}
    for i in S0.C.disasm(S0.img[s:call],s):
        o=i.op_str;m=i.mnemonic;p=o.split(', ')
        if m=='adrp': P[p[0]]=int(p[1][1:],16)
        elif m=='mov' and '#' in o and p[0][0] in 'wx': X[p[0][1:]]=int(p[1][1:],0)&(1<<64)-1
        elif m=='movk' and isinstance(X.get(p[0][1:]),int):
            sh=int(p[2].split('#')[1]) if len(p)>2 else 0; r=p[0][1:]; X[r]=X[r]&~(0xffff<<sh)|int(p[1][1:],16)<<sh
        elif m in('add','sub') and p[0][0]=='w' and isinstance(X.get(p[1][1:]),int) and p[2].startswith('#'):
            v=int(p[2][1:],0)<<(12 if 'lsl #12' in o else 0); X[p[0][1:]]=X[p[1][1:]]+(v if m=='add' else -v)
        elif m=='add' and p[0][0]=='x' and len(p)==3 and isinstance(X.get(p[2][1:]),int) and 0x27000<X[p[2][1:]]<0x28800: X[p[0][1:]]=('o',X[p[2][1:]])
        elif m=='mov' and p[1][0] in 'wx' and p[0][0] in 'wx': X[p[0][1:]]=X.get(p[1][1:])
        elif m=='fmov' and p[0][0]=='s' and '#' in o: S[p[0]]=float(p[1][1:])
        elif m=='ldr' and p[0][0]=='s':
            k=re.match(r's\d+, \[(x\d+), #(0x[0-9a-f]+)\]',o); S[p[0]]=round(fl(S0.f32(P[k.group(1)]+int(k.group(2),16))),3) if k and k.group(1) in P else None
        elif m in('str','stp','stur'):
            k=re.search(r'\[x\d+, x(\d+)\]',o); off=None
            if k and isinstance(X.get(k.group(1)),int): off=X[k.group(1)]
            k=re.search(r'\[x(\d+)(?:, #(0x[0-9a-f]+|\d+))?\]',o)
            if off is None and k and isinstance(X.get(k.group(1)),tuple): off=X[k.group(1)][1]+int(k.group(2) or '0',0)
            if off is not None and 0x27e54<=off<0x27e5c or off==0x27e60: 
                r=p[0]; v=S.get(r) if r[0]=='s' else (fl(X[r[1:]]) if isinstance(X.get(r[1:]),int) else r); out.append((hex(off),v))
    return out[-4:]
for l in open('/tmp/w/port/tab.c'):
    m=re.search(r'S\((0x[0-9a-f]+),(\d+),\d+\),\s+/\* (?:PS4 )?(0x[0-9a-f]+)',l)
    if m:
        a,b=int(m.group(1),16)-4,int(m.group(3),16); k=bisect.bisect_left(A,b); b=b if A[k]==b and pi[k][1]=='call' else A[k-1]
        print(hex(a),hex(b),m.group(2),'SW',sw2(a),'PS4',ps2(b))
