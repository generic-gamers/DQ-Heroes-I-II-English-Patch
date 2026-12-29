# DQH1 description windows with the letter size and line spacing the PS4 uses (build 39, 100% letters). Lines are counted by the real y positions.
import sys,struct,pickle,emu,build17,re,collections,os
from unicorn.arm64_const import *
from t10 import E1,ST1
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); from textbuild import to_game
A=[r for r in pickle.load(open(os.environ['DQH_WORK']+'/build/text_aud.pkl','rb')) if r[1]=='/dqh1/' and r[8]]
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ; X19=0x31090000
P28=float(os.environ.get('DQH_FSCALE','0.8'))>=1
rng=lambda a,b,c=2:[r for r in A if r[2]==3 and r[5]==c and a<=r[4]<=b]
item=rng(609,1107); ab=rng(235,448); mon=[r for r in A if r[2]==7 and r[5]==2]
S=28 if P28 else 32
J=[('item 0x17e028',0x17e028,S,16,321,3,item),('item 0x183924',0x183924,S,16,321,3,item),('recipe 0x1886d0',0x1886d0,S,16,321,3,rng(1155,1296)),('item 0x1b167c',0x1b167c,S,16,321,3,item),('item 0x1bb860',0x1bb860,S,16,321,3,item),
 ('item 0x1bdf90',0x1bdf90,S,16,320,3,item),('item 0x1e6cf0',0x1e6cf0,S,16,321,3,item),('item 0x1fbaa0',0x1fbaa0,S,16,321,3,item),('ability 0x178bc4',0x178bc4,S,16,385,3,ab),('0x196480',0x196480,S,8,385,3,ab),('0x196640',0x196640,S,8,416,3,ab),
 ('trophy',0x296de8,S,8,513,3,rng(2580,2629)),('monster ally',0x18db60,32,8,480,4,mon),('settings help',0x1c6c94,32,16,640,3,rng(3041,3054)),('control method',0x1a2c5c,28,12,644,2,[r for r in A if r[0]=='TT-02846']+rng(3100,3100,0)),
 ('camera help box 768',0x15fc80,32,8,728,2,rng(3038,3054)),('old box 720',0x15fc80,32,8,664,2,rng(3038,3054))]
for nm,ra,sz,sp,W,NL,R in J:
    H=collections.Counter(); bad=[]; over=[]; hs=set()
    for r in R:
        b=to_game(r[8],'cp932'); mu.mem_write(emu.STR,b+b'\0'*4)
        e.st1(x=100.,y=100.,size=28. if 'trophy' in nm and P28 else 28. if 'control' in nm else 32.); mu.mem_write(ST1+0x24,struct.pack('<f',float(sp))); e.quads(Q,460); mu.reg_write(emu.X[5],0)
        mu.mem_write(X19,b'\0'*0x200); mu.mem_write(X19+0x90,struct.pack('<f',768. if '768' in nm else 720.)); mu.reg_write(UC_ARM64_REG_X19,X19)
        e.call(0x158db4,[ST1,Q,emu.STR,460,0],lr=ra+4); d=[q for q in e.d1(Q,460) if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]
        need=len(re.sub(rb'\s',b'',re.sub(rb'\x1b(R|..)',b'',b))); x2=max(q[0][2] for q in d); ys=max(q[0][1] for q in d); n=round((ys-100)/(sz+sp))+1; H[n]+=1; hs.add(round(max(q[0][3]-q[0][1] for q in d)))
        if len(d)<need or x2>100+W+4: bad.append((r[0],len(d),need,round(x2-100)))
        if n>NL: over.append((r[0],n,r[8].replace('\n',' ')[:70]))
    print(nm,'texts',len(R),'lines',dict(H),'letter heights',hs,'bad',len(bad),bad[:3],'more than',NL,'lines:',len(over),over[:4])
