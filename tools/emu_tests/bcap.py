import sys,struct,pickle
sys.path.insert(0,'/tmp/w')
import harness
from unicorn import *
from unicorn.arm64_const import *
recs=pickle.load(open('/tmp/w/ips_v122.pkl','rb'))
def f2u(f): return struct.unpack('<I',struct.pack('<f',f))[0]
def run(s,cap,width=1920.0,scale=0.8333,flag=0):
    mu=harness.make(patches={a:b for a,b in recs})
    mu.mem_map(0x31000000,0x400000)
    OBJ=0x31000000; STR=0x31300000; QUAD=0x31310000
    mu.mem_write(STR,s.encode()+b'\0')
    def wf(off,v): mu.mem_write(OBJ+off,struct.pack('<f',v))
    wf(0x27e4c,100.0); wf(0x27e50,50.0); wf(0x27e5c,20.0); wf(0x27e64,scale); wf(0x27e6c,width)
    mu.mem_write(OBJ+0x27e8c,bytes([flag]))
    def hook(uc,addr,sz,ud):
        lr=uc.reg_read(UC_ARM64_REG_LR)
        if addr==0xdc1d70:
            p=uc.reg_read(UC_ARM64_REG_X0); n=uc.reg_read(UC_ARM64_REG_X2); v=uc.reg_read(UC_ARM64_REG_X1)&0xff
            uc.mem_write(p,bytes([v])*n)
        uc.reg_write(UC_ARM64_REG_PC,lr)
    for a in (0xdc1d70,0xdc13d0): mu.hook_add(UC_HOOK_CODE,hook,begin=a,end=a+4)
    mu.reg_write(UC_ARM64_REG_SP,0x40080000)
    for r,v in ((UC_ARM64_REG_X0,OBJ),(UC_ARM64_REG_X1,QUAD),(UC_ARM64_REG_X2,STR),(UC_ARM64_REG_X3,cap),(UC_ARM64_REG_X4,0)):
        mu.reg_write(r,v)
    mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    try: mu.emu_start(0x8af9dc,0x7ffff000,count=5000000)
    except UcError as e: return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)))
    vis=0; xs=[]
    for i in range(cap):
        q=bytes(mu.mem_read(QUAD+i*0x48,0x48))
        if not q[8]&0x80: vis+=1; xs.append(round(struct.unpack('<f',q[0x28:0x2c])[0],1))
    return vis,xs
if __name__=='__main__':
    for s in ('knight aberrant','abcdefghijklmnop','knight\naberrant'):
        print(repr(s),run(s,12))
