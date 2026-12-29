# DQH2 battle balloon, whole real path: open 0x9a7cf8, update 0x9a8024 per frame, draw 0x9a8378. Prints/collects what is inside the visible area.
import sys,pickle,collections
from d2bal import *

BAL=0x31400000-0x8000+0x1000 if 0 else 0x313e0000
mu.mem_write(BAL,b'\0'*0x2100); BOX=BAL+0x1528
TXT=[None]
def stub(uc,a,sz,u):
    lr=uc.reg_read(UC_ARM64_REG_LR)
    if a==0x6ee128: uc.reg_write(X[0],TXT[0])
    elif a==0x7b9900: uc.reg_write(X[0],0x313d0000)
    else: uc.reg_write(X[0],0)
    uc.reg_write(UC_ARM64_REG_PC,lr)
for a_ in(0x6ee128,0xad5230,0x7b9900,0x84a35c,0x8a2e88): mu.hook_add(UC_HOOK_CODE,stub,begin=a_,end=a_+3)
g=lambda p: struct.unpack('<Q',mu.mem_read(p,8))[0]
mu.mem_write(0x313d00a8,struct.pack('<f',1/60))
c=g(0x183f6c0); mu.mem_write(c,struct.pack('<Q',0x313c0000)); mu.mem_write(0x313c0018,struct.pack('<Q',0x313c1000)); mu.mem_write(0x313c1034,struct.pack('<i',3000)); mu.mem_write(0x313c1044,struct.pack('<ii',300,5))
c=g(0x1840a10); mu.mem_write(c,struct.pack('<Q',0x31340000-0x0)) if 0 else None
def put(t): 
    s=0x31301000 if TXT[0]!=0x31301000 else 0x31302000; mu.mem_write(s,t.replace('\\e','\x1b').encode()+b'\0'); TXT[0]=s
def opn(t,spk=5,force=0): put(t); e.setup(); e.call(0x9a7cf8,[BAL,spk,TXT[0],1,0,0])
RN=0x31210000
def frame(): e.call(0x9a8024,[BOX],f0=1/60)
def draw():
    P=0x31240000; mu.mem_write(P,struct.pack('<QQQIIB',0,1,0x31320000,1000,0,1)); mu.mem_write(RN+0xc0a8,struct.pack('<Q',0x31260000)); mu.mem_write(RN+0xc0b0,struct.pack('<ii',0,0)); mu.mem_write(RN+0xc0d4,b'\0')
    mu.mem_write(0x31260000,b'\0'*0x4000)
    e.draws=[]; 
    e.call(0x9a8378,[BOX]); b0=0x31260000; end=g(RN+0xc0a8); out=[]
    k=b0
    while k<end:
        q,q2,l=struct.unpack('<QQi',mu.mem_read(k,20)); k+=24
        if q in(BOX,BOX+0x20): continue
        if (q2-q)%0x48==0: out+=e.draw(q,(q2-q)//0x48)
    clip=struct.unpack('<4i',mu.mem_read(BOX+0x10,16)); return out,clip
def rows(D):
    r={}
    L=letters(e,D)
    for (q,u,c),ch in list(zip(D,L))[::2]: r.setdefault(round(q[1],1),[]).append((q[0],ch,q[2],q[3]))
    return r
if __name__=='__main__':
    # state 2 and same speaker -> second message is added below
    for a_,b_ in (("Let's goo over spells and abilities next! Both ooze up Magic Points, or MP for short!","That blue bar in the bottom-left of the screen is your MP gauge. Goo on, try oozing an ability!"),):
        opn(a_)
        print('box',struct.unpack('<4f',mu.mem_read(BAL+0x203c,16)),'lines',struct.unpack('<i',mu.mem_read(BOX+0x78,4)))
        for i in range(260): frame()
        D,cl=draw(); print('visible area',cl); [print('  y',y,''.join(x[1] for x in v),'| right',round(max(x[2] for x in v)),'bottom',round(v[0][3])) for y,v in sorted(rows(D).items())]
        mu.mem_write(BAL+8,struct.pack('<i',2)); opn(b_)
        for i in range(400):
            frame()
            if i in(20,60,110,170,399):
                D,cl=draw(); print('second message, frame',i); [print('  y',y,'IN ' if cl[1]-1<=y+4 and v[0][3]-6<=cl[1]+cl[3] else 'out',''.join(x[1] for x in v)) for y,v in sorted(rows(D).items())]
