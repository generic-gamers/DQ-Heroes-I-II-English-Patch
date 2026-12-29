# DQH2 battle balloon (0x9a7cf8 -> 0x9a8700): lines needed by every battle chatter text (entry 37), Switch box and PS4 box
import sys,pickle,collections
from emu import *
e=Emu(build17.final()); mu=e.mu
def setup():
    P=0x31240000; mu.mem_write(P,struct.pack('<QQQIIB',0,1,0x31320000,1000,0,1)); c=struct.unpack('<Q',mu.mem_read(0x183bf18,8))[0]; mu.mem_write(c,struct.pack('<Q',P)); e.quads(0x31320000,600)
    RN=0x31210000; c=struct.unpack('<Q',mu.mem_read(0x183d708,8))[0]; mu.mem_write(c,struct.pack('<Q',RN)); mu.mem_write(RN+0xc0a8,struct.pack('<Q',RN+0xa8)); mu.mem_write(RN+0xc0d0,struct.pack('<i',-1))
setup()
for nm,off,cnt in (('Lazarel',0x27ee4,0x27fa4),('Teresa',0x27f44,0x27fa8)):
    cap=struct.unpack('<I',mu.mem_read(0x9076e8,4))[0]>>5&0xffff; n=e.call(0x907740,[STATE,STATE+off,cap,e.text(nm)]); mu.mem_write(STATE+cnt,struct.pack('<I',n))
a=[0x31220000+0x100*i for i in range(5)]
def lines(text,boxw,h,pad,L,spc,size=30.0):
    a1,a2,a3,a4,sty=a
    mu.mem_write(a1,struct.pack('<ff',192,112)); mu.mem_write(a2,struct.pack('<ff',boxw,h)); mu.mem_write(a3,struct.pack('<ff',size,size)); mu.mem_write(a4,struct.pack('<ff',*pad))
    st=bytearray(0x60); struct.pack_into('<Q',st,0,e.text(text)); struct.pack_into('<f',st,0xc,spc); struct.pack_into('<i',st,0x10,L); struct.pack_into('<I',st,0x1c,0x4b0); struct.pack_into('<iii',st,0x20,-1,0,-1); struct.pack_into('<i',st,0x2c,-1)
    mu.mem_write(sty,bytes(st)); mu.mem_write(OBJ,b'\0'*0x540); e.setup(); e.call(0x9a8700,[OBJ]+a); return struct.unpack('<ii',mu.mem_read(OBJ+0x74,8))
if __name__=='__main__':
    A=[r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb')) if r[1]=='/dqh2/' and r[2]==37 and r[8]]
    S=collections.Counter(); P=collections.Counter(); O=[]
    for r in A:
        t=r[8]
        if not isinstance(t,str) or t[:1]=='\x02': S['skip']+=1; continue
        n,l=lines(t,688.,114.,(60.,24.),2,6.); n2,l2=lines(t,772.,126.,(60.,16.),3,2.); S[l]+=1; P[l2]+=1
        if l>2: O.append((r[0],l,l2,t))
    print('texts',len(A),'Switch box',dict(S),'PS4 box',dict(P)); pickle.dump(O,open('/tmp/w/sub/ov_d2bal.pkl','wb'))
    for o in O[:25]: print(o)
