# DQH1 hero select descriptions (build 38): builder entered with x30 = 0x2ab274, as after the tail jump at 0x2acd30 (caller 0x2ab270)
import sys,struct,re,emu,build17
from emu import *; from t10 import E1,ST1
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); from textbuild import to_game
import pickle
A=pickle.load(open('/tmp/w/trial36/build/text_aud.pkl','rb'))
T=[r[8] for r in A if r[1]=='/dqh1/' and r[2]==3 and r[5]==0 and r[4] in (3086,3090)]
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ
def run(t,lr,size=28.):
    b=to_game(t,'cp932'); mu.mem_write(emu.STR,b+b'\0'*4); e.st1(x=100.,y=100.,size=size); mu.mem_write(ST1+0x24,struct.pack('<f',8.)); e.quads(Q,255); mu.reg_write(emu.X[5],0)
    e.call(0x158db4,[ST1,Q,emu.STR,255,0],lr=lr); d=[q for q in e.d1(Q,255) if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]
    return len({round(q[0][1]) for q in d}),round(max(q[0][2] for q in d)-100),len(d),len(re.sub(r'\s','',t))
bad=0
for t in T:
    new=run(t,0x2ab274); old=run(t,0x2acd34+0x100000)  # a return address that is in no table = what v1.24 did
    ok=new[0]<=3 and new[0]>=2 and new[1]<=392+28 and new[2]>=new[3]; bad+=not ok
    print('new lines',new[0],'right',new[1],'letters',new[2],'/',new[3],'| v1.24 lines',old[0],'right',old[1],'|',t[:50])
print('hero select bad',bad)
