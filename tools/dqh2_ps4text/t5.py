# existing hero-select / name-entry caves still intact, allocation failure, title menu values, record overlap
from emu import *
import pickle
from t2 import und
new=build17.final(); e=Emu(new); A=0x31310000
# allocation failure -> plain cut, no crash
def noalloc(uc,a,s,u): uc.reg_write(X[0],0); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
e2=Emu(new); e2.mu.mem_write(0x253e800+12,struct.pack('<I',1)); e2.setup(); e2.quads(A,8); e2.call(0x8af9dc,[STATE,A,e2.text('Ingredients'),8,0]); print('no memory ->',und(letters(e2,e2.draw(A,8))))
# padded mode (w4=1) keeps its behaviour when the text fits
for r,t in ((pickle.load(open('/tmp/w/base11a.pkl','rb')),'v1.22'),(new,'new')):
    q=Emu(r); q.setup(); q.quads(A,20); n=q.call(0x8af9dc,[STATE,A,q.text('Fits here'),20,1]); print(t,'w4=1 returns',n,'visible',len(q.draw(A,20))//2)
# identical output for texts that fit (positions, colours) apart from the capital
b=Emu(pickle.load(open('/tmp/w/base11a.pkl','rb'))); diff=0
for t in ('Yes','Attack 120','HP 34/120','Knight Aberrant','\\eP2 Reset','Line one\nLine two','\\eC9Red\\eR text'):
    for al in (0,1,2,4):
        o=[]
        for q in (b,e): q.setup(al=al,x=500.0); q.quads(A,40); q.call(0x8af9dc,[STATE,A,q.text(t),40,0]); o.append(q.draw(A,40))
        diff+= o[0]!=o[1]
print('texts that fit: differences vs v1.22 =',diff)
import struct as s
img=bytearray(open('/home/claude/w/pt/main_upd.bin','rb').read()); 
for a,c in new: img[a:a+len(c)]=c
f=lambda r,sh: s.unpack('<f',s.pack('<I',r))[0]
e.mu.mem_write(0x31000000,b'\0'*0x4000)
def skip(uc,a,z,u): uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
e.mu.hook_add(UC_HOOK_CODE,skip,begin=0x8cbf5c,end=0x8cbf5f)
sp=0x40180000-0x20; 
e.mu.mem_write(sp,b'\0'*0x40)
e.mu.reg_write(UC_ARM64_REG_SP,sp); e.mu.reg_write(X[0],OBJ); e.mu.reg_write(UC_ARM64_REG_LR,RET); e.mu.emu_start(0x916eec,0x917148,count=100000)
print('title: right edge',s.unpack('<I',e.mu.mem_read(OBJ+0xd0,4))[0],'PS4 640 |',e.rf(OBJ+0x194),'PS4 500 | rows',[e.rf(OBJ+0xe58+0x1d0*i) for i in range(4)],'PS4 484 | font',e.rf(OBJ+0xfe0),'| cursor',e.rf(OBJ+0xe5c),'|',[e.rf(OBJ+o) for o in (0x18c,0x190,0x198)])
