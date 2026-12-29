import sys,struct,pickle
sys.path.insert(0,'/tmp/w'); sys.path.insert(0,'/tmp/w/port')
from unicorn import *
from unicorn.arm64_const import *
import build17
R=pickle.load(open('/home/claude/w/pt/rela.pkl','rb')); SR=pickle.load(open('/home/claude/w/pt/symrel.pkl','rb')); SY=pickle.load(open('/home/claude/w/pt/syms.pkl','rb'))
X=[globals()['UC_ARM64_REG_X%d'%i] for i in range(29)]
def _rl():
    im=open('/home/claude/w/pt/main_upd.bin','rb').read(); ok=lambda k: struct.unpack_from('<Q',im,k+8)[0]&0xffffffff in(0x403,0x101,0x401,0x402) and struct.unpack_from('<Q',im,k)[0]<0x2540000
    a=b=0xf43ee0
    while ok(a-24): a-=24
    while ok(b): b+=24
    return a,b
RL=_rl()
OBJ=0x31000000; STATE=0x31100000; CELL=0x31080000; STR=0x31300000; HEAP=0x32000000; RET=0x7ffff000
class Emu:
    def __init__(s,recs):
        img=bytearray(open('/home/claude/w/pt/main_upd.bin','rb').read())
        for a,b in recs: img[a:a+len(b)]=b
        mu=s.mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM); mu.mem_map(0,0x2540000); mu.mem_write(0,bytes(img))
        for add,l in R.items():
            for off,t,sy in l:
                if sy==0 and t==0x403: mu.mem_write(off,struct.pack('<Q',add))
        # relocation records changed by the patch (address or target)
        for a,b in recs:
            if RL[0]<=a<RL[1]:
                k=RL[0]+(a-RL[0])//24*24; off,info,add=struct.unpack_from('<QQq',img,k)
                if info==0x403: mu.mem_write(off,struct.pack('<Q',add))
        for n,of in SR.items():
            if n in SY and SY[n][0]:
                for o in of: mu.mem_write(o,struct.pack('<Q',SY[n][0]))
        for a,z in ((0x30000000,0x100000),(0x31000000,0x400000),(HEAP,0x200000),(0x40000000,0x200000),(RET&~0xfff,0x1000)): mu.mem_map(a,z)
        got=struct.unpack('<Q',mu.mem_read(0x183a008,8))[0]; mu.mem_write(got,struct.pack('<Q',STATE)); s.vt=struct.unpack('<Q',mu.mem_read(0x1838308,8))[0]+0x10
        s.draws=[]; s.allocs=0; s.calls=0
        def h(uc,a,sz,u):
            lr=uc.reg_read(UC_ARM64_REG_LR); r=lambda i: uc.reg_read(X[i])
            if a==0xdc1d70: uc.mem_write(r(0),bytes([r(1)&255])*r(2))
            elif a==0xdc0ab0: uc.mem_write(r(0),bytes(uc.mem_read(r(1),r(2))))
            elif a==0x8a520c:
                b=bytes(uc.mem_read(r(2),0x600)).split(b'\0')[0][:(r(1)&0xffffffff)-1]+b'\0'; uc.mem_write(r(0),b)
            elif a==0xadf800: s.allocs+=1; uc.reg_write(X[0],HEAP); assert r(1)<0x200000,hex(r(1)); s.allocsz=r(1)
            elif a==0xbb6f64: s.draws.append((struct.unpack('<4f',uc.mem_read(r(1),16)),struct.unpack('<4f',uc.mem_read(r(2),16)),r(3)&0xffffffff))
            elif a==0x6b9e24: uc.reg_write(X[0],0)
            uc.reg_write(UC_ARM64_REG_PC,lr)
        for a in (0xdc1d70,0xdc0ab0,0x8a520c,0xadf800,0xbb6f64,0x6b9e24,0x57a2a0,0xdc13d0,0xbb2fa8,0xbb28d4,0xab327c,0xbb26dc,0xbb3694,0xbb2870): mu.hook_add(UC_HOOK_CODE,h,begin=a,end=a+3)
    def wf(s,o,v): s.mu.mem_write(STATE+o,struct.pack('<f',v))
    def rf(s,a): return struct.unpack('<f',s.mu.mem_read(a,4))[0]
    def call(s,fn,args,f0=0.0,f1=0.0,lr=RET,x19=None,n=20000000):
        mu=s.mu; mu.reg_write(UC_ARM64_REG_SP,0x40180000)
        for i,v in enumerate(args): mu.reg_write(X[i],v)
        if x19 is not None: mu.reg_write(X[19],x19)
        mu.reg_write(UC_ARM64_REG_S0,struct.unpack('<I',struct.pack('<f',f0))[0]); mu.reg_write(UC_ARM64_REG_S1,struct.unpack('<I',struct.pack('<f',f1))[0])
        sent={k:0x1111*k for k in range(20,29)}
        for k,v in sent.items(): mu.reg_write(X[k],v)
        mu.reg_write(UC_ARM64_REG_LR,lr)
        try: mu.emu_start(fn,lr,count=n)
        except UcError as x: print("PC",hex(mu.reg_read(UC_ARM64_REG_PC)),"LR",hex(mu.reg_read(UC_ARM64_REG_LR))); raise
        assert mu.reg_read(UC_ARM64_REG_PC)==lr,('did not return',hex(mu.reg_read(UC_ARM64_REG_PC)))
        assert mu.reg_read(UC_ARM64_REG_SP)==0x40180000
        for k,v in sent.items(): assert mu.reg_read(X[k])==v,('x%d clobbered'%k)
        return mu.reg_read(X[0])
    def setup(s,size=36.0,x=100.0,y=100.0,cap1=1,wrap=0,W=1920.0,spc=8.0,al=0):
        for o,v in ((0x27e4c,x),(0x27e50,y),(0x27e54,size),(0x27e58,size),(0x27e5c,size/2),(0x27e60,size),(0x27e64,size/36),(0x27e68,spc),(0x27e6c,W),(0x27e70,0),(0x27e90,12.0)): s.wf(o,v)
        for o,v in ((0x27e74,14),(0x27e78,14),(0x27e7c,15),(0x27e80,15),(0x27e84,1),(0x27e88,al),(0x27e94,0)): s.mu.mem_write(STATE+o,struct.pack('<i',v))
        s.mu.mem_write(STATE+0x27e8c,bytes([wrap])); s.mu.mem_write(STATE+0x27e9b,bytes([cap1]))
    def quads(s,a,n):
        for i in range(n): s.mu.mem_write(a+i*0x48,struct.pack('<QI',s.vt,0x80000900|0x80)+b'\0'*0x3c)
    def draw(s,a,n):
        s.draws=[]; q=a; end=a+n*0x48; LIST=0x31200000; s.mu.mem_write(LIST,b'\0'*0xc100)
        while q!=end: q=s.call(0x908c3c,[q,0x31250000,LIST]); assert q<=end
        return s.draws
    def text(s,t): s.mu.mem_write(STR,t.replace('\\e','\x1b').encode()+b'\0'); return STR
# glyph index from uv: letters are 1/N wide cells of the ASCII sheet
def letters(e,draws):
    s10=e.rf(0x10029b0); out=[]
    for rect,uv,c in draws:
        k=round(uv[0]/s10); out.append(chr(k+32) if 0<=k<96 and abs(uv[1])<2 else '#')
    return ''.join(out)
