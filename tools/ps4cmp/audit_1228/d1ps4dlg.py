# Line breaks of DQH1 text: the patched Switch builder against the PS4 builder itself (ps4build.py). args: parts part
import sys,struct,pickle,os,re
N,K=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x']
sys.path[:0]=['/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/ps4cmp','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools']
import ps4build as P
import emu,build17; from t10 import E1,ST1
from textbuild import to_game
A=[r for r in pickle.load(open(os.environ['DQH_WORK']+'/build/text_aud.pkl','rb')) if r[1]=='/dqh1/' and r[8] and '%' not in r[8] and '\\eS' not in r[8] and '\n' not in r[8] and '\x02' not in r[8]]
rng=lambda a,b,c=2:[r for r in A if r[2]==3 and r[5]==c and a<=r[4]<=b]
item=rng(609,1107); J=[('item',0x17e028,28.,16.,321.,item),('item 320',0x1bdf90,28.,16.,320.,item),('recipe',0x1886d0,28.,16.,321.,rng(1155,1296)),('ability',0x178bc4,28.,16.,385.,rng(235,448)),('ability 416',0x196640,28.,8.,416.,rng(235,448)),('trophy',0x296de8,28.,8.,513.,rng(2580,2629)),
 ('monster ally',0x18db60,32.,8.,480.,[r for r in A if r[2]==7 and r[5]==2]),('settings',0x1c6c94,32.,16.,640.,rng(3038,3054)),('camera',0x15fc80,32.,8.,728.,rng(3038,3054)),('dialogue 992',0x1ac4e0,32.,8.,992.,[r for r in A if r[2]==4])]
J=J[-1:]
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ; X19=0x31090000; BX=0x31095000; SPV=0x40180000
from unicorn.arm64_const import *
def sw(b,ra,sz,W):
    mu.mem_write(emu.STR,b+b'\0'*4); mu.mem_write(0x253e820,b'\0'*0x4f8); mu.mem_write(X19,b'\0'*0x200); mu.mem_write(X19+0x90,struct.pack('<f',768.)); mu.reg_write(UC_ARM64_REG_X19,X19)
    e.st1(x=100.,y=100.,size=28. if ra==0x296de8 else 32.); e.quads(Q,460); mu.reg_write(emu.X[5],0)
tot=bad=0
for nm,ra,sz,sp,W,R in J:
    n=0; diff=[]
    for r in R[K::N]:
        t=r[8]; b=to_game(t,'cp932')
        sw(b,ra,sz,W)
        if ra==0x1ac4e0: mu.mem_write(BX,struct.pack('<4f',1152.,192.,0,0)); mu.mem_write(SPV+0x10,struct.pack('<Q',BX))   # speech window: the width comes from the box size on the caller's stack
        e.call(0x158db4,[ST1,Q,emu.STR,460,0],lr=ra+4)
        o=bytes(mu.mem_read(0x253e820,0x4f0)).split(b'\0')[0]; ls=[len(re.sub(rb'\x1b(R|C.)',b'',re.sub(rb'\x1b[MP].',b'#',x))) for x in o.split(b'\n')]
        p,_=P.lines(t.replace('\\e','\x1b').encode(),sz,W,sp); n+=1      # the PS4 draws the space at a line end only if it still fits
        if len(ls)!=len(p) or any(q not in(l,l+1) for l,q in zip(ls,p)): diff.append((r[0],ls,p))
    tot+=n; bad+=len(diff); print(nm,'texts',n,'different from the PS4 program',len(diff),diff[:3],flush=True)
print('total',tot,'different',bad)
