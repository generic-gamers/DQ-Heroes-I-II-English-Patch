# DQH1 windows with PS4 wrap width: the texts that belong there, through the real builder and measurer with the window's own call address
import sys,struct,pickle,emu,build17,re,collections
from unicorn.arm64_const import *
from t10 import E1,ST1
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); from textbuild import to_game
A=[r for r in pickle.load(open('/tmp/w/trial36/build/text_aud.pkl','rb')) if r[1]=='/dqh1/' and r[8]]
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ
rng=lambda a,b,c=2:[r for r in A if r[2]==3 and r[5]==c and a<=r[4]<=b]
J=[('item description',0x17e028,32,321,3,rng(609,1107)),('recipe',0x1886d0,32,321,3,rng(1155,1296)),('ability',0x178bc4,32,385,3,rng(235,448)),('trophy',0x296de8,32,513,3,rng(2580,2629)),
 ('monster ally',0x18db60,32,480,3,[r for r in A if r[2]==7 and r[5]==2]),('settings help',0x1c6c94,32,640,2,rng(3048,3054)),('control method',0x1a2c5c,28,644,2,[r for r in A if r[0]=='TT-02846']+rng(3100,3100,0))]
for nm,ra,sz,W,NL,R in J:
    H=collections.Counter(); bad=[]; over=[]
    for r in R:
        b=to_game(r[8],'cp932'); mu.mem_write(emu.STR,b+b'\0'*4); e.st1(x=100.,y=100.,size=float(sz)); mu.mem_write(ST1+0x24,struct.pack('<f',8.)); e.quads(Q,460); mu.reg_write(emu.X[5],0)
        e.call(0x158db4,[ST1,Q,emu.STR,460,0],lr=ra+4); d=[q for q in e.d1(Q,460) if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]
        need=len(re.sub(rb'\s',b'',re.sub(rb'\x1b(R|..)',b'',b))); x2=max(q[0][2] for q in d); ys=max(q[0][1] for q in d); n=round((ys-100)/(sz+8))+1; H[n]+=1
        if len(d)<need or x2>100+W+28: bad.append((r[0],len(d),need,x2))
        if n>NL: over.append((r[0],n,r[8].replace('\n',' ')[:80]))
    print(nm,'texts',len(R),'lines',dict(H),'bad',len(bad),bad[:3],'more than',NL,'lines:',len(over),over[:6])
