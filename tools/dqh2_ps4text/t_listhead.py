# Heading of the list windows (DQH2 0x8b7734, DQH1 0x1637ec): runs the complete window routine of the game, then takes the entry it put on the draw list.
# The entry must end inside the 16 letter slots of the window (object + 0x248 .. + 0x6c8) and every letter of the heading must be drawn, at the place where one long
# array would put it. Usage: t_listhead.py file.ips
import sys,struct,pickle,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools')
import emu; from emu import *; from t10 import E1,ST1; from textbuild import to_game
def ips(p):
    d=open(p,'rb').read(); i=5; o=[]
    while d[i:i+4]!=b'EEOF':
        a,n=struct.unpack_from('>IH',d,i); i+=6
        if n: o.append((a-0x100,d[i:i+n])); i+=n
        else: n,=struct.unpack_from('>H',d,i); o.append((a-0x100,d[i+2:i+3]*n)); i+=3
    return o
REC=ips(sys.argv[1]); LST=0x31210000; O=0x31020000; CB=0x7ffff100; SEN=0xABABABAB
A=pickle.load(open(os.environ['DQH_WORK']+'/build/text_aud.pkl','rb'))
H2=[r[8] for r in A if r[1]=='/dqh2/' and r[2]==30 and r[8]]; H1=[r[8] for r in A if r[1]=='/dqh1/' and r[2]==3 and 4401<=r[4]<=4455 and r[8]]
H1+=['W'*30]; H2+=['W'*30,'M'*16,'M'*17]
G={2:dict(E=Emu,fn=0x8b7734,lst=0x183d708,cur=0xc0a8,cnt=0xc0b0,enc='utf-8',stub=(0xad861c,),skip=(0xf4,5),hid=0xd4,draw=0x908c3c,bld=0x8af9dc),
   1:dict(E=E1,fn=0x1637ec,lst=0x1836aa0,cur=0x6098,cnt=0x60a0,enc='cp932',stub=(),skip=(0xf0,4),hid=0xd0,draw=0x1a8494,bld=0x158db4)}
TS={2:STATE,1:ST1}; tot=bad=0
for g in(2,1):
    c=G[g]; e=c['E'](REC); mu=e.mu; P=lambda a,f,*v: mu.mem_write(a,struct.pack('<'+f,*v)); U=lambda a,f: struct.unpack('<'+f,mu.mem_read(a,struct.calcsize('<'+f)))
    def ret(uc,a,s,u): uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    for a in c['stub']: mu.hook_add(UC_HOOK_CODE,ret,begin=a,end=a+3)
    def cb(uc,a,s,u): uc.reg_write(X[0],STR); ret(uc,a,s,u)
    mu.hook_add(UC_HOOK_CODE,cb,begin=CB,end=CB+3); mu.mem_write(CB,b'\x1f\x20\x03\xd5'*32)
    P(U(c['lst'],'Q')[0],'Q',LST)
    if g==1: P(U(0x183f9f8,'Q')[0],'Q',ST1)
    SB=STATE+0x27e40 if g==2 else ST1; cap={}
    def snap(uc,a,sz,u):
        if uc.reg_read(X[1])==O+0x248: cap.update(st=bytes(uc.mem_read(SB,0x190)),f=(uc.reg_read(UC_ARM64_REG_S0),uc.reg_read(UC_ARM64_REG_S1)),r=[uc.reg_read(X[i])&0xffffffff for i in(3,4,5)])
    mu.hook_add(UC_HOOK_CODE,snap,begin=c['bld'],end=c['bld']+3)
    for t in(H2 if g==2 else H1):
        tot+=1; b=to_game(t,c['enc']); n=len(t); why=[]
        # reference: the same text in an array with room for all letters
        def run(ref):
            mu.mem_write(O,b'\0'*0x1000); P(O+c['skip'][0],'I',c['skip'][1]); mu.mem_write(O+c['hid'],b'\1'); P(O+0x6d8,'Q',CB); P(O+0x10c,'4f',200.,100.,420.,300.)
            e.quads(O+0x248,16); P(O+0x6c8,'I',0); P(O+0x6cc,'I',SEN); mu.mem_write(STR,b+b'\0'*4)
            mu.mem_write(LST,b'\0'*0x10000); P(LST+c['cur'],'Q',LST+0xd000)
            e.setup(size=30.,W=1920.,spc=12.) if g==2 else e.st1()
            e.call(c['fn'],[O])
            ent=[U(LST+0xd000+i*0x18,'QQI') for i in range(U(LST+c['cnt'],'I')[0])]; return [x for x in ent if x[0]==O+0x248]
        ent=run(0)
        if len(ent)!=1: why.append('no entry')
        else:
            s,end,k=ent[0]; slots=(end-s)/0x48
            if end>O+0x6c8: why.append('draws %d slots of 16'%slots)
            if U(O+0x6cc,'I')[0]!=SEN: why.append('field after the count overwritten')
            def draw(s,end):
                q=s; e.draws=[]; L=0x31200000; mu.mem_write(L,b'\0'*0xc100)
                while q<end: q=e.call(c['draw'],[q,0x31250000,L])
                return list(e.draws)
            vis=lambda d:[(tuple(round(v,3) for v in r),tuple(round(v,5) for v in u),k) for r,u,k in d if r[2]>r[0]]
            try:
                got=vis(draw(s,end)); R_=0x31028000; e.quads(R_,64); mu.mem_write(SB,cap['st'])
                fl=[struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0] for v in cap['f']]; mu.reg_write(X[5],cap['r'][2])
                k=e.call(c['bld'],[TS[g],R_,STR,64,cap['r'][1]],f0=fl[0],f1=fl[1],lr=CB+0x40)&0xffffffff; want=vis(draw(R_,R_+k*0x48))
                m=len([1 for x in t if x not in ' \n'])
                if not want or len(want)//2 not in(m,k): why.append('reference: %d pictures for %d letters'%(len(want),m))
                if sorted(got)!=sorted(want): why.append('drawn letters differ from the reference (%d of %d)'%(len(set(got)&set(want)),len(want)))
                wd=max(r[2] for r,u,_ in want)-min(r[0] for r,u,_ in want)
            except Exception as x: why.append('CRASH while drawing: %r'%(x,)); e=None
        if why: bad+=1
        print('DQH%d %2d %-34r %s'%(g,n,t[:32],'; '.join(why) or 'ok, %d slots, width %.0f'%(slots,wd)))
        if e is None:
            break
print('headings',tot,'failed',bad); sys.exit(bad>0)
