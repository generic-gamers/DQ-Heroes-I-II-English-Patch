# DQH1: width table of tools/namefmt/wrap1.c through the real builder: every call address, a long text. Wrapping windows: lines within the width, label limits: text squeezed to it, all others: unchanged.
import sys,struct,re,emu,build17
from emu import *; from t10 import E1,ST1
src=open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/namefmt/wrap1.c').read(); a,b=src.split('const unsigned maxw[]'); P=lambda s:[(int(x,16),eval(w)) for x,w in re.findall(r'S\((0x[0-9a-f]+), ([0-9 +]+)\)',s)]
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ; mu.mem_map(0x50000000,0x100000); O=0x50010000
mu.mem_write(O+0x90,struct.pack('<f',1160.)); mu.mem_write(O+0x18c,struct.pack('<4f',148.,116.,500.,178.))
T='A rather long line of text that will not fit into any small window of the game, so that it has to be broken'; L='Mysterious Martial Artist of the Realm'
def run(t,ra,s0=0.,size=32.,cap=300):
    e.st1(x=100.,y=100.,size=size); mu.mem_write(ST1+0x24,struct.pack('<f',8.)); e.quads(Q,cap); mu.mem_write(emu.STR,t.encode()+b'\0'*4); mu.reg_write(emu.X[5],0); mu.reg_write(X[20],O)
    # x20 is set by call() itself: use the hook below
    n=e.call(0x158db4,[ST1,Q,emu.STR,cap,0],f0=s0,lr=ra,x19=O); d=[q[0] for q in e.d1(Q,cap) if q[1][:2]!=(0.,0.)]; end=struct.unpack('<f',mu.mem_read(ST1,4))[0]
    return len({round(r[1]) for r in d}),max(r[2] for r in d)-100,len(d)
W=dict(P(a)); bad=0
for ra,w in P(a.split('sites2[]')[0])[:33]+[(0x1bbbb0,321),(0x1bbcd8,321)]+P(a.split('sites2[]')[1]):   # build 38: the 2 sort labels and sites2 too
    if w==0: continue
    W1=((int(1160/32)-2)*32+24) if w==1 else w; n,x,k=run(T,ra); bad+=x>W1+26 or n<(1 if W1>1100 else 2); print(hex(ra),w,'lines',n,'right',round(x)) if x>W1+26 else 0
free=run(L,0x31ff0000 if 0 else emu.RET)
# 28 Dec 2026: squeezed or not is decided by the advance width (sum of the letter widths), not by the right edge of the last letter picture
import json,os; _W=json.load(open(os.path.join(os.environ['DQH_WORK'],'build','ascii_widths.json')))['dqh1']; ADV=sum(_W[ord(c)-32] for c in L)
for ra,w in P(b):
    if ra in(0x178490,0x1dd95c,0x1fb860): continue   # need other window values: d1lim7.py
    W1=w if w<1024 else 648-(w-1024); n,x,k=run(L,ra); ok=n==1 and k==free[2] and (abs(x-W1)<=28 if ADV>W1 else abs(x-free[1])<1); bad+=not ok
    if not ok: print(hex(ra),w,'right',round(x),'unlimited',round(free[1]),n,k)
for ra,w in P(b)[:5]: n,x,k=run('Slime',ra); bad+=abs(x-run('Slime',emu.RET)[1])>.5
print('unlimited width',free,'wrong',bad)
