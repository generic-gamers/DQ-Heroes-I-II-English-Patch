import sys,struct,pickle
sys.path.insert(0,'/tmp/w')
import harness
from unicorn import *
from unicorn.arm64_const import *
import msgwin
recs=pickle.load(open('/tmp/w/ips_v122.pkl','rb'))
def f2u(f): return struct.unpack('<I',struct.pack('<f',f))[0]
def baseline():
    P={}
    for a,b in recs: P[a]=b
    return P
def run(text,patched,boxw=1000.0,pad=40.0,fontH=40.0,spacing=8.0,verbose=False):
    P=baseline()
    if patched: P.update(msgwin.patches())
    mu=harness.make(patches=P)
    mu.mem_map(0x31000000,0x400000)
    OBJ=0x31000000; STATE=0x31100000; STR=0x31300000; STYLE=0x31310000; A1=0x31320000; A2=0x31320010; A3=0x31320020; A4=0x31320030
    SP=0x40080000
    mu.mem_map(0x40000000-0x100000,0x100000) if False else None
    mu.mem_write(STR,text.encode('utf-8')+b'\0')
    # GOT: [0x183a008] -> cell ; [cell] -> STATE
    got=struct.unpack('<Q',mu.mem_read(0x183a008,8))[0]
    mu.mem_write(got,struct.pack('<Q',STATE))
    mu.mem_write(A1,struct.pack('<ff',100.0,100.0)); mu.mem_write(A2,struct.pack('<ff',boxw,240.0))
    mu.mem_write(A3,struct.pack('<ff',36.0,fontH)); mu.mem_write(A4,struct.pack('<ff',pad,20.0))
    st=bytearray(0x60)
    struct.pack_into('<Q',st,0,STR); struct.pack_into('<f',st,0xc,spacing); struct.pack_into('<i',st,0x10,3)
    st[0x14]=0;st[0x15]=1;struct.pack_into('<I',st,0x1c,0x4b0); struct.pack_into('<i',st,0x20,-1);struct.pack_into('<ii',st,0x28,-1,-1)
    mu.mem_write(STYLE,bytes(st))
    def hook(uc,addr,sz,ud):
        lr=uc.reg_read(UC_ARM64_REG_LR)
        if addr==0xdc1d70: # memset
            p=uc.reg_read(UC_ARM64_REG_X0); n=uc.reg_read(UC_ARM64_REG_X2); v=uc.reg_read(UC_ARM64_REG_X1)&0xff
            uc.mem_write(p,bytes([v])*n); uc.reg_write(UC_ARM64_REG_PC,lr)
        elif addr==0xdc0ab0: # memcpy
            d=uc.reg_read(UC_ARM64_REG_X0); s=uc.reg_read(UC_ARM64_REG_X1); n=uc.reg_read(UC_ARM64_REG_X2)
            uc.mem_write(d,bytes(uc.mem_read(s,n))); uc.reg_write(UC_ARM64_REG_PC,lr)
        elif addr==0x8a520c: # string copy (dst,cap,src)
            d=uc.reg_read(UC_ARM64_REG_X0); c=uc.reg_read(UC_ARM64_REG_X1)&0xffffffff; s=uc.reg_read(UC_ARM64_REG_X2)
            b=bytes(uc.mem_read(s,0x400)).split(b'\0')[0][:c-1]+b'\0'
            uc.mem_write(d,b); uc.reg_write(UC_ARM64_REG_PC,lr)
        elif addr==0x6b9e24:
            uc.reg_write(UC_ARM64_REG_X0,0); uc.reg_write(UC_ARM64_REG_PC,lr)
        elif addr==0x57a2a0:
            uc.reg_write(UC_ARM64_REG_PC,lr)
        elif addr==0xdc13d0:
            uc.reg_write(UC_ARM64_REG_PC,lr)
    for a in (0xdc1d70,0xdc0ab0,0x8a520c,0x6b9e24,0x57a2a0,0xdc13d0):
        mu.hook_add(UC_HOOK_CODE,hook,begin=a,end=a+4)
    mu.mem_write(0x30100000+0,b'\0'*0x40000) if False else None
    trace=[]
    mu.hook_add(UC_HOOK_CODE,lambda uc,a,sz,ud: (trace.append(a), trace.__delitem__(0) if len(trace)>40 else None),begin=0x8a0000,end=0xdc3000)
    mu.reg_write(UC_ARM64_REG_SP,SP)
    for r,v in ((UC_ARM64_REG_X0,OBJ),(UC_ARM64_REG_X1,A1),(UC_ARM64_REG_X2,A2),(UC_ARM64_REG_X3,A3),(UC_ARM64_REG_X4,A4),(UC_ARM64_REG_X5,STYLE)):
        mu.reg_write(r,v)
    mu.reg_write(UC_ARM64_REG_LR,0x7ffff000)
    try: mu.emu_start(msgwin.FN,0x7ffff000,count=20000000)
    except UcError as e:
        return ('ERR',str(e),hex(mu.reg_read(UC_ARM64_REG_PC)),[hex(x) for x in trace[-12:]])
    cnt=struct.unpack('<i',mu.mem_read(OBJ+0x74,4))[0]
    lines=struct.unpack('<i',mu.mem_read(OBJ+0x78,4))[0]
    out={'glyphs':cnt,'lines':lines,'flag_state':mu.mem_read(STATE+0x27e8c,1)[0],'width_state':struct.unpack('<f',mu.mem_read(STATE+0x27e6c,4))[0],
         'boxh':struct.unpack('<i',mu.mem_read(OBJ+0x1c,4))[0]}
    fr=0x3650 if patched else 0x2450
    base=SP-0x80-fr+0x50
    q=[]
    for i in range(min(cnt,200)):
        x,y=struct.unpack('<ff',mu.mem_read(base+i*0x48+0x28,8)); q.append((round(x,1),round(y,1)))
    out['quads']=q
    return out
if __name__=='__main__':
    t="Right, time to head out for Dunisia. The city itself lies across the Grand Dunes. It's quite a long way. Oh, which reminds me..."
    for p in (False,True): print(p,run(t,p))
