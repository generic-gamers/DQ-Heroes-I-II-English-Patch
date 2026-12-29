import struct,numpy as np,collections,re,sys
sys.path.insert(0,'/tmp/w')
M=open('/tmp/w/pt/main_upd.bin','rb').read(); a=np.frombuffer(M[:0xdc2440],dtype='<u4').astype(np.int64)
def movs(v): 
    m=(a&0xffffffe0)==(0x52800000|(v<<5)); return [int(i)*4 for i in np.where(m)[0]]
def nextbl(x,n=8):
    r=[]
    for k in range(x//4,x//4+n):
        w=int(a[k])
        if w>>26==0x25:
            o=w&0x3ffffff; o=o-0x4000000 if o&0x2000000 else o; r.append(k*4+o*4); break
    return r
I={2:{'e3':[3001,3877,3929,3971,3975,3982,4065,4104]},}
D1=[3001,3877,3929,3971,3975,3982,4065,4104]; D36=[147,160,188,203,218,267,442,741,748,1377]; D39=[5,6,11,16,17,19,20,23]; D42=[1163,1683,2046,2442]
def scan(ids,lo,hi):
    c=collections.Counter(); hit=collections.defaultdict(list)
    for v in ids:
        for x in movs(v):
            if lo<=x<hi:
                for t in nextbl(x): hit[t].append((v,hex(x),'w%d'%(a[x//4]&31)))
    for t,l in sorted(hit.items(),key=lambda z:-len({q[0] for q in z[1]}))[:6]: print(hex(t),'distinct',len({q[0] for q in l}),l[:16])

