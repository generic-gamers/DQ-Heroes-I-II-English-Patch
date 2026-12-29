# DQH1: accented letters and long typed names through the real builder / measurer / second measurer
import sys,struct,emu,build17
from unicorn.arm64_const import *
from t10 import E1,ST1
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools')
from textbuild import to_game,width,GAME
from fontpatch import EXT,CODE
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ; g=GAME['/dqh1/']; OUT=0x31094000
def cell(u):
    r=round(u[1]*2048); 
    if r in(2016,1984): i=round(u[0]*2048/20); return chr(32+i) if r==2016 else EXT.get(0xa0+i,'?%d'%i)
    return 'W%d'%(round(u[1]*64)*64+round(u[0]*64))
def run(b,size=32.,cap=200,names=None):
    e.st1(x=100.,y=100.,size=size); mu.mem_write(ST1+0x24,struct.pack('<f',8.))
    if names: setn(*names)
    e.quads(Q,cap); mu.mem_write(emu.STR,b+b'\0'*4); mu.reg_write(emu.X[5],0)
    n=e.call(0x158db4,[ST1,Q,emu.STR,cap,0],lr=0x31ff0000 if 0 else emu.RET)&0xffffffff
    d=[q for q in e.d1(Q,cap) if q[1][:2]!=(0.,0.)]
    endx=struct.unpack('<f',mu.mem_read(ST1,4))[0]
    e.st1(x=100.,y=100.,size=size); 
    if names: setn(*names)
    mu.mem_write(OUT,struct.pack('<4f',size,size,0,0)); mu.reg_write(emu.X[5],1); mu.reg_write(emu.X[6],0)
    m=e.call(0x15dcb8,[ST1,emu.STR,OUT,OUT+8,0],f0=8.0,f1=1920.0)&0xffffffff; w,h=struct.unpack('<2f',mu.mem_read(OUT+8,8))
    return ''.join(cell(q[1]) for q in d),[(q[0][0],q[0][2]) for q in d],endx-100,n,w,m
NM=0x31098000
def setn(a,b,hero=1):
    for k,s in((0,a),(1,b)): mu.mem_write(NM+0x40*k,s+b'\0')
    global CUR; CUR=(NM,NM+0x40); e.call(0x1a64bc,[ST1,hero])
def hk(uc,a,sz,u):
    uc.reg_write(emu.X[0],CUR[1] if uc.reg_read(emu.X[0])&0xffffffff==11 else CUR[0]); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
mu.hook_add(UC_HOOK_CODE,hk,begin=0x336c0,end=0x336c3) if 'UC_HOOK_CODE' in globals() else None
if __name__=='__main__':
    from unicorn import UC_HOOK_CODE; mu.hook_add(UC_HOOK_CODE,hk,begin=0x336c0,end=0x336c3)
    bad=0
    for t in('Alcobaça','naïve Groß Rá','‘Übel’ “café” ÆæŒœ','plain ~^|{}@$=_`','ÄÖÜäöüßÇÉçàâèéêëîïôûùœºÀÂŒÈÊËÎÏÔÙÛÌìÒòÑñÁáÍíÓóÚú¿¡Øø'):
        s,x,w,n,mw,m=run(to_game(t,'cp932')); ew=width(t,g); ok=s[::2]==t; q={round(b-a,1) for a,b in x}
        print(ok,repr(t),repr(s) if not ok else '','width',round(w,1),round(mw,1),round(ew,1),'count',n,m,'quad widths',q); bad+=not ok or abs(w-ew)>.2 or abs(mw-ew)>.2
    for a,b in(('Luceus','Aurora'),('Ångström'.replace('Å','Ä'),'Zoë'),('ABCDEFGHIJ','éèàüöäßçñø'),('アクト','メーア'),('A','b c')):
        for hero in(0,1):
            for code in('\\eS0','\\eS1','\\eS2','\\eS3'):
                s,x,w,n,mw,m=run(to_game(code+'!','cp932'),names=(to_game(a,'cp932'),to_game(b,'cp932'),hero))
                if hero==0: print(a,b,hero,code,repr(s),round(w,1),round(mw,1),n,m,{round(q-p,1) for p,q in x})
                bad+=abs(w-mw)>.2
    print('bad',bad)
