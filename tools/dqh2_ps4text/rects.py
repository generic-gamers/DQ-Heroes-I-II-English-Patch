# all sprite-rectangle tables: Switch main vs PS4 executables
import struct
I=open('/home/claude/w/pt/main_upd.bin','rb').read()
U='/mnt/user-data/uploads/DQ Heroes I+II/'
P1=open(U+'DQ Heroes (PS4) (USA)/CUSA02769/eboot.bin','rb').read(); P2=open(U+'DQ Heroes II (PS4) (USA)/CUSA06740/eboot.bin','rb').read()
OK={16,32,64,128,256,512,1024,2048,4096}
def tables(d,lo,hi):
    T=[]; o=lo
    while o<hi:
        r=struct.unpack_from('<8H',d,o)
        if r[1]==0 and r[0]<40 and r[6] in OK and r[7] in OK and r[4] and r[5] and r[2]+r[4]<=r[6] and r[3]+r[5]<=r[7]:
            L=[r]; q=o+16
            while q<hi:
                s=struct.unpack_from('<8H',d,q)
                if s[1]!=len(L) or s[6] not in OK or s[7] not in OK or s[0]>=40: break
                L.append(s); q+=16
            if len(L)>=4: T.append((o,L)); o=q; continue
        o+=8
    return T
if __name__=='__main__':
    S=tables(I,0xe00000,0x1840000)
    A=[('d1',t) for t in tables(P1,0,len(P1)-64)]+[('d2',t) for t in tables(P2,0,len(P2)-64)]
    print(len(S),len(A))
    for o,L in S:
        best=max(A,key=lambda a:sum(x==y for x,y in zip(L,a[1][1]))-abs(len(L)-len(a[1][1]))*.01)
        g,(po,PL)=best; eq=sum(x==y for x,y in zip(L,PL))
        print(hex(o),len(L),'texs',sorted({r[0] for r in L}),{r[0]:(r[6],r[7]) for r in L} if len({r[0] for r in L})<14 else '','| PS4',g,hex(po),len(PL),'equal',eq,'DIFF' if eq!=len(L) or len(L)!=len(PL) else '')
