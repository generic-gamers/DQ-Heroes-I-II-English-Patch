# DQH1 dialogue window (0x1ac150): every line of entry 4 through the real code, box as patched; all letters inside the clipping area?
import sys,struct,pickle,emu,build17,time
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *
from t10 import E1,ST1
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools')
N,K=int(sys.argv[1]),int(sys.argv[2])
B=pickle.load(open('/tmp/w/trial_new/build/text_entries.pkl','rb'))[('/dqh1/',4)]
e=E1(build17.final()); mu=e.mu
img=bytes(mu.mem_read(0,0x580000))
# box values as the patched game code sets them (site 0x162330)
def imm(a): w=struct.unpack_from('<I',img,a)[0]; return struct.unpack('<f',struct.pack('<I',((w>>5)&0xffff)<<16))[0]
KIND=sys.argv[3]
Wd,X,Y,Hg,SZ,PX,PY,GAP,NL,MW={'dialogue':(imm(0x162430),imm(0x162444),844,192,32,80,40,8.,3,992),'balloon':(imm(0x20d20c),156,188,136,28,76,24,6.,3,644),'low':(676,212,884,152,32,150,40,8.,2,480)}[KIND]
if KIND=='balloon': assert (Wd,)==(748.,) and img[0x20d278:0x20d27c]==bytes.fromhex('68008052')
print(KIND,'box x',X,'width',Wd)
from unicorn import UcError
def stub(uc,a,s,u): uc.reg_write(emu.X[0],0); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
for a in (0x383bc0,0x465a68): mu.hook_add(UC_HOOK_CODE,stub,begin=a,end=a+3)
BL=0x31090000; mu.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:(uc.mem_write(BL,b'\0'*16),uc.reg_write(emu.X[0],BL),uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))),begin=0x33640,end=0x33643)
got=struct.unpack('<Q',mu.mem_read(0x183f9f8,8))[0]; mu.mem_write(got,struct.pack('<Q',ST1))
T1=0x31092000; g=struct.unpack('<Q',mu.mem_read(0x183c998,8))[0]; mu.mem_write(g,struct.pack('<Q',T1)); mu.mem_write(T1+0x18,struct.pack('<Q',T1+0x100)); mu.mem_write(T1+0x144,struct.pack('<f',30.))
W=0x31010000; A=0x31093000
from textbuild import xl_parse,container_parse
from textbuild import to_game
ALL=[r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb')) if r[1]=='/dqh1/' and r[2]==3 and 2230<=r[4]<2280 and '\u3002' in str(r[7])]
A8={r[0]:r for r in ALL}; rows=[to_game(r[8],'cp932') if isinstance(r[8],str) else r[8] for r in ALL]
print('rows',len(rows)); rows=rows[K::N]; bad=0; mx=0; my=0; t0=time.time(); lc=0
H={}; OV=[]; TT=[r[0] for r in ALL][K::N]
for ri,b in enumerate(rows):
    if b[:1]==b'\x02': continue
    mu.mem_write(emu.STR,b+b'\0'*4); mu.mem_write(W,b'\0'*0x5200); mu.mem_write(ST1,b'\0'*0x400); e.quads(W+0x78,128); e.quads(W+0x2478,128)
    mu.mem_write(W+0x512c,struct.pack('<I',0x218))
    mu.mem_write(A,struct.pack('<2f',X,Y)); mu.mem_write(A+8,struct.pack('<2f',Wd,Hg)); mu.mem_write(A+16,struct.pack('<2f',SZ,SZ)); mu.mem_write(A+24,struct.pack('<2f',PX,PY))
    mu.mem_write(A+0x40,struct.pack('<Qiffi4BIi4BI',emu.STR,-1,GAP,1920.,NL,0,1,0,0,0x218,-1,0,0,0,0,0))
    e.call(0x1ac150,[W,A,A+8,A+16,A+24,A+0x40]); n=struct.unpack('<i',mu.mem_read(W+0x4878,4))[0]; d=e.d1(W+0x78,128)
    d=[q for q in d if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]
    clip=struct.unpack('<4i',mu.mem_read(W+0x38,16)); L=emu.letters(e,d).replace(' ','')
    want=sum(1 for c in b.replace(b'\x1b',b'\\e').decode('cp932') if 0)  
    import re
    plain=re.sub(rb'\x1b..',b'',b); need=len(re.sub(rb'[\s]',b'',plain)); 
    x2=max(q[0][2] for q in d); x1=min(q[0][0] for q in d); y2=max(q[0][3] for q in d); y1=min(q[0][1] for q in d); mx=max(mx,x2); my=max(my,y2)
    vis=[q for q in d if q[0][3]>q[0][1]]; n2=len([1 for c in L])
    nl=round((y2-clip[1]+GAP)/(SZ+GAP)); H[nl]=H.get(nl,0)+1
    ok=n2>=need and x1>=X+PX-1 and x2<=min(X+PX+MW+28,X+Wd) and y1>=clip[1]-1 and nl<=NL
    if nl>NL: OV.append((TT[ri],nl))
    if not ok:
        bad+=1
        if bad<5: print('BAD',plain[:70],'letters',n2,'need',need,'x',x1,x2,'y',y1,y2,clip)
pickle.dump(OV,open('/tmp/w/sub/ov_%s.pkl'%KIND,'wb'))
print('lines',len(rows),'line counts',H,'bad',bad,'rightmost',mx,'limit',X+PX+MW,'lowest',my,'clip',clip,'allocs',e.allocs,round(time.time()-t0),'s')
