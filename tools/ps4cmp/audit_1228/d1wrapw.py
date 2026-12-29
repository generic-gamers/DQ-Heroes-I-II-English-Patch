import pickle,re,struct,bisect,sys
sys.path.insert(0,'/tmp/w')
from ps41 import T
I=pickle.load(open('/tmp/w/d1ps4_ins.pkl','rb'))
idx={a:k for k,(a,s,m,o) in enumerate(I)}
starts,out=pickle.load(open('/tmp/w/d1ps4_wrapfn.pkl','rb'))
def ripf(k):
    a,s,m,o=I[k]; mm=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
    if not mm: return None
    t=a+s+int(mm.group(2),16)*(1 if mm.group(1)=='+' else -1)
    if not 0<=t<len(T)-4: return None
    return struct.unpack('<f',T[t:t+4])[0]
f2=lambda h: struct.unpack('<f',struct.pack('<I',int(h,16)))[0]
R=[]
for f,flags,cs in out:
    for fa in flags:
        k=idx[fa]; w=None; sp=None
        for j in range(k-30,k+12):
            a,s,m,o=I[j]
            mm=re.search(r'\+ 0x28\], (0x[0-9a-f]+)$',o)
            if mm: w=f2(mm.group(1))
            elif re.search(r'\+ 0x28\], xmm0$',o): w='xmm0'
            mm=re.search(r'\+ 0x24\], (0x[0-9a-f]+)$',o)
            if mm: sp=f2(mm.group(1))
        consts=[round(ripf(j),2) for j in range(k-30,k) if ripf(j) is not None]
        R.append((f,fa,cs,w,sp,consts))
        print(hex(f),'flag',hex(fa),'calls',[hex(c) for c in cs],'width',w,'spacing',sp,'consts',consts[-6:])
pickle.dump(R,open('/tmp/w/d1ps4_wrapw.pkl','wb'))
