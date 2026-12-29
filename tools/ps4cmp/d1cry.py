# DQH1 windows that got their PS4 width now: battle cries (28 px, 280), subtitles (1632), 960 window. Old text (hand-made breaks, build 35) against new.
import sys,struct,pickle,re,collections,emu,build17
from emu import *; from t10 import E1,ST1
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); from textbuild import to_game
L=lambda p:{(r[0],r[2],r[4],r[5]):r[8] for r in pickle.load(open(p+'/text_aud.pkl','rb')) if r[1]=='/dqh1/'}
N,O_=L('/tmp/w/trial36/build'),L('/tmp/w/build_t27'); e=E1(build17.final()); mu=e.mu; Q=emu.OBJ
def run(t,ra,size):
    e.st1(x=100.,y=100.,size=size); mu.mem_write(ST1+0x24,struct.pack('<f',8.)); e.quads(Q,400); mu.mem_write(emu.STR,to_game(t,'cp932')+b'\0'*4); mu.reg_write(emu.X[5],0)
    e.call(0x158db4,[ST1,Q,emu.STR,400,0],lr=ra,x19=0x31010000); d=[q[0] for q in e.d1(Q,400) if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]
    return len({round(r[1]) for r in d}),round(max(r[2] for r in d)-100)
for nm,ra,sz,W,ks in(('battle cries',0x229724,28.,280,[k for k in N if k[1]==6 and k[3] in(0,1)]),('subtitles',0x1aafa8,40.,1632,[k for k in N if k[1]==101][::4])):
    n=collections.Counter(); o=collections.Counter(); wide=0; ex=[]
    for k in ks:
        if not N[k]: continue
        a=run(N[k],ra,sz); b=run(O_[k],emu.RET,sz); n[a[0]]+=1; o[b[0]]+=1; wide+=a[1]>W+26; 
        if a[0]>=4 and len(ex)<5: ex.append((k[0],a,b,N[k][:60]))
    print(nm,len(ks),'lines now',dict(n),'before',dict(o),'too wide',wide,ex)
