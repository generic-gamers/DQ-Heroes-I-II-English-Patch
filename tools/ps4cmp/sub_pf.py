import struct,random
from unicorn import *; from unicorn.arm64_const import *
import pickle
R=pickle.load(open('/home/claude/w/pt/rela.pkl','rb'))
img=open('/tmp/w/pt/main_upd.bin','rb').read()
X=[globals()['UC_ARM64_REG_X%d'%i] for i in range(29)]
def mk():
    mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM); mu.mem_map(0,0x2540000); mu.mem_write(0,img)
    for add,l in R.items():
        for off,t,sy in l:
            if sy==0 and t==0x403: mu.mem_write(off,struct.pack('<Q',add))
    mu.mem_map(0x30000000,0x100000); mu.mem_map(0x40000000,0x100000); mu.mem_map(0x7ffff000,0x1000)
    mu.reg_write(UC_ARM64_REG_CPACR_EL1,3<<20)
    def h(uc,a,sz,u):
        r=lambda i: uc.reg_read(X[i])
        if a==0xdc1d70: uc.mem_write(r(0),bytes([r(1)&255])*r(2))
        elif a==0xdc0ab0: uc.mem_write(r(0),bytes(uc.mem_read(r(1),r(2))))
        elif a==0xdc1440:
            s=r(0); n=0
            while uc.mem_read(s+n,1)!=b'\0': n+=1
            uc.reg_write(X[0],n)
        else: raise Exception('import call',hex(a))
        uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,h,begin=0xdc0000,end=0xdc2440)
    return mu
def run(mu,fn,fmt,args,fl=(),size=256):
    mu.mem_write(0x30000000,b'\xaa'*0x400); mu.mem_write(0x30001000,fmt+b'\0'); p=0x30002000; g=[]
    for v in args:
        if isinstance(v,bytes): mu.mem_write(p,v+b'\0'); g.append(p); p+=len(v)+1
        else: g.append(v&0xffffffffffffffff)
    sp=0x400f0000; mu.reg_write(UC_ARM64_REG_SP,sp)
    for i,v in enumerate([0x30000000,size,0x30001000]+g[:5]): mu.reg_write(X[i],v)
    for i,v in enumerate(g[5:]): mu.mem_write(sp+8*i,struct.pack('<Q',v))
    for i in range(8): mu.reg_write(globals()['UC_ARM64_REG_D%d'%i],struct.unpack('<Q',struct.pack('<d',fl[i]))[0] if i<len(fl) else 0)
    mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    try: mu.emu_start(fn,0x7ffff000,count=2000000)
    except Exception as e: return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)))
    return bytes(mu.mem_read(0x30000000,size+8)).split(b'\0')[0],mu.reg_read(X[0])&0xffffffff
if __name__=='__main__':
    m=mk(); random.seed(1); bad=0; n=0
    F=[(b'%s x%d',[b'iron sword',3]),(b'%d%%',[45]),(b'%05d|%-5d|%5d|%+d',[12,34,-56,7]),(b'%x %X %08x %u',[255,48879,4660,2**32-1]),(b'%w',[123]),(b'%3w|%03w',[7,8]),(b'%c%c',[65,66]),(b'%5s|%-5s|%.2s',[b'abc',b'de',b'fghij']),(b'%s',[b'\x83X\x83\x89']),(b'%s',['スライム'.encode()]),(b'%lld %llu',[2**40,2**41]),(b'%ld %i',[5,6]),(b'%*d',[6,42]),(b'%p',[4096]),(b'%o',[8]),(b'%W',[12]),(b'%S',[b'ab']),(b'\x83X%d\x83\x89',[4]),(b'\x1bC9%s\x1bR %d',[b'a',1]),(b'%2d:%02d',[3,4]),(b'%s %d %s %d %s %d',[b'a',1,b'b',2,b'c',3])]
    for f,a in F:
        r=[run(m,x,f,a) for x in(0x14d98c,0x8a520c)]; n+=1
        if r[0]!=r[1]: print('DIFF',f,a,r)
        else: print('same',f,r[0])
    for f in (b'%f',b'%.1f',b'%5.2f',b'%.0f',b'%g',b'%e',b'%03.1f'):
        for v in (0.0,1.5,-2.25,99.95,1234.5678,0.05): 
            r=[run(m,x,f,[],(v,)) for x in(0x14d98c,0x8a520c)]
            if r[0]!=r[1]: print('DIFF',f,v,r); bad+=1
    for s in (1,2,5,10): 
        r=[run(m,x,b'%s-%d',[b'abcdefgh',12345],size=s) for x in(0x14d98c,0x8a520c)]; print('size',s,r)
    print('float diffs',bad)
