# Name entry window of DQH2 in both places (hero screen, online name): real constructor 0xaa66c8 and real draw function 0xa75700, old and new program.
# Checks: every write stays inside the window (or, hero screen, its added memory), and every entry of the draw list is a valid quad.
import struct,sys,math
from d2five import *
HEAD={'hero':'Please choose a name for your hero.','online':'Enter an online name.'}   # TT-19757, TT-19971
SUB={'hero':0x24b8,'online':0x3b260}; SIZE={'hero':0x579a0,'online':0x68000}; WIN=0x2378
def run(rec,kind,name='',patch=True):
    e=Emu(rec); mu=e.mu; mu.mem_map(0x50000000,0x200000); O=0x50010000; mu.mem_write(O,b'\xcd'*0x100000)
    vt=struct.unpack('<Q',mu.mem_read(0x183ebb0,8))[0]+0x10
    for a,b in ((0xdc1040,'200080d2'),(0xdc2390,'1f2003d5')): mu.mem_write(a,bytes.fromhex(b)+bytes.fromhex('c0035fd6'))   # C++ initialise-once guard
    def cosf(uc,a,sz,u): v=struct.unpack('<f',struct.pack('<I',uc.reg_read(UC_ARM64_REG_S0)))[0]; uc.reg_write(UC_ARM64_REG_S0,struct.unpack('<I',struct.pack('<f',math.cos(v)))[0]); uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    mu.hook_add(UC_HOOK_CODE,cosf,begin=0xdc18b0,end=0xdc18b3)
    mu.mem_write(O,struct.pack('<Q',vt if kind=='hero' else 0x1234567)); W=O+SUB[kind]
    e.setup(24.,0,0,1,0,1920.,0.); CTX=0x31200000; mu.mem_write(CTX,b'\0'*0xc200); mu.mem_write(struct.unpack('<Q',mu.mem_read(0x183d708,8))[0],struct.pack('<Q',CTX))
    mu.mem_write(CTX+0xc0a8,struct.pack('<Q',CTX+0xa8)); mu.mem_write(CTX+0xc0d0,struct.pack('<i',4))
    mu.mem_write(W,b'\0'*WIN); e.call(0xaa66c8,[W])
    mu.mem_write(W+0x2360,b'\0'*0x18); nm=name.encode(); mu.mem_write(W+0x2310,nm+b'\0'); mu.mem_write(W+0x2370,struct.pack('<i',len(name))); mu.mem_write(W+0x2323,HEAD[kind].encode()+b'\0')
    if kind=='hero': # as after the patched constructor: marker is only relevant for the (never existing) second window
        mu.mem_write(O+0x551a0,b'\0'*(SIZE['hero']-0x551a0))
    bad=[]
    def w(uc,acc,a,sz,v,u):
        if O<=a<O+0x100000:
            ok=W<=a<W+WIN or (kind=='hero' and 0x551a0<=a-O<SIZE['hero'])
            if not ok: bad.append(a-O)
    h=mu.hook_add(UC_HOOK_MEM_WRITE,w); e.call(0xa75700,[W]); mu.hook_del(h)
    n,tot=struct.unpack('<II',mu.mem_read(CTX+0xc0b0,8)); L=[struct.unpack('<QQ',mu.mem_read(CTX+0xa8+k*0x18,16)) for k in range(n)]
    good={struct.unpack('<Q',mu.mem_read(W+o,8))[0] for o in(0,0x70,0xe0,0x148,0x270,0x1d28)}|{e.vt}; broken=0; q=[]
    for a,z in L:
        if a-O in range(0,0x100000) and z-a and (z-a)%0x48==0:
            for p in range(a,z,0x48):
                if struct.unpack('<Q',mu.mem_read(p,8))[0] not in good: broken+=1
        elif struct.unpack('<Q',mu.mem_read(a,8))[0] in(0,0xcdcdcdcdcdcdcdcd): broken+=1
    assert sum(z-a for a,z in L)==tot,('byte count',hex(sum(z-a for a,z in L)),hex(tot))
    # double registered memory = drawn twice
    R=sorted(L); over=[(hex(R[i][0]-W),hex(R[i][1]-W),hex(R[i+1][0]-W)) for i in range(len(R)-1) if R[i][1]>R[i+1][0]]
    # letters
    txt=[]
    for a,z in L:
        if (z-a)%0x48==0 and not broken and struct.unpack('<Q',mu.mem_read(a,8))[0]==e.vt: txt.append((hex(a-O if not W<=a<W+WIN else a-W),letters(e,e.draw(a,(z-a)//0x48)[::2])))
    return dict(entries=n,bad_writes=len(bad),range=(hex(min(bad)),hex(max(bad))) if bad else '',broken=broken,overlap=over),txt,[ (a-W,z-W) for a,z in L]
if __name__=='__main__':
    old,new=ips('/tmp/w/port/internal_32.ips'),build17.final()
    for kind in SUB:
        for nm,rec in (('original',[]),('build 32',old),('new',new)):
            for name in ('','Lazarel' if rec else 'Lazare'):
                try: r,t,l=run(rec,kind,name); print(f'{kind:7}{nm:9}{name:8}',r); 
                except Exception as x: print(f'{kind:7}{nm:9}{name:8}','ERROR',repr(x)[:200]); continue
                if name: print('       name  :',''.join(x[1] for x in t if len(x[1])==1),'| heading:',[x for x in t if len(x[1])>1])
