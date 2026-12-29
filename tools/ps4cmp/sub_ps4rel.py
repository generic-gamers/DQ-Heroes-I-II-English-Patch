import sys,struct; sys.path.insert(0,'/tmp/w'); import x86
def rels(g):
    d,segs=x86.load(g); eh=0x20+struct.unpack_from('<H',d,0x18)[0]*32
    ph=struct.unpack_from('<Q',d,eh+0x20)[0]; pn=struct.unpack_from('<H',d,eh+0x38)[0]
    P=[struct.unpack_from('<IIQQQQQQ',d,eh+ph+i*56) for i in range(pn)]
    dl=[s for s in segs if s[3]==0x61000000][0]; dy=[p for p in P if p[0]==2][0]
    base=dl[2]; o=base+dy[2]-[p for p in P if p[0]==0x61000000][0][2]; D={}
    while 1:
        t,v=struct.unpack_from('<QQ',d,o); o+=16
        if t==0: break
        D[t]=v
    R={}
    ra,rs=D.get(0x6100002f),D.get(0x61000031)
    for i in range(rs//24):
        a,inf,add=struct.unpack_from('<QQq',d,base+ra+24*i)
        if inf&0xffffffff==8: R[a]=add
    return d,segs,R
if __name__=='__main__':
    d,segs,R=rels('II'); print(len(R))
    def off(v):
        for a,b,o,t in segs:
            if a<=v<b and t in(1,0x61000010): return o+v-a
    for nm,b in(('E',0xf86250),('I',0xf863c0)):
        print(nm); 
        for i in range(0x17): print(i,'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i],hex(R.get(b+16*i,0)),hex(struct.unpack_from('<Q',d,off(b+16*i+8))[0]) if off(b+16*i+8) else None)
