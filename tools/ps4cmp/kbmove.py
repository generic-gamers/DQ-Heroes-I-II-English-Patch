# Cursor movement of the name entry: our routine (tools/ps4kb kmove, both games) against the PS4 program itself (DQH1 0x2a47d0) run in a CPU emulator, for every
# key, every button and press / held.
import sys,struct; sys.path[:0]=['/tmp/w','/tmp/w/port']
from ps4seg import E,rels
from unicorn import *
from unicorn.x86_const import *
import emu,build17
from emu import Emu,X
from unicorn.arm64_const import *
p=E(1); R=rels(p); D=0x3c90; B=0x10000000
mu=Uc(UC_ARCH_X86,UC_MODE_64); hi=max(a+n for a,n,o,t in p.L if t in(1,0x61000010)); mu.mem_map(B,(hi+0x1fffff)&~0xfffff)
for a,n,o,t in p.L:
    if t in(1,0x61000010): mu.mem_write(B+a,p.d[o:o+n])
for a,v in R.items(): mu.mem_write(B+a,struct.pack('<Q',B+v))
mu.mem_map(0x20000000,0x100000); mu.mem_map(0x30000000,0x10000); O=0x20010000; IN=[0,0]
def h(uc,a,s,u):
    a-=B-D; di=uc.reg_read(UC_X86_REG_RDI)&0xffffffff
    if a==0x1ab260: uc.reg_write(UC_X86_REG_RAX,1 if IN[0]&di else 0)
    elif a==0x1ab290: uc.reg_write(UC_X86_REG_RAX,1 if IN[1]&di else 0)
    elif a==0x4d7dd0: IN.append(1)
    else: return
    sp=uc.reg_read(UC_X86_REG_RSP); r,=struct.unpack('<Q',uc.mem_read(sp,8)); uc.reg_write(UC_X86_REG_RSP,sp+8); uc.reg_write(UC_X86_REG_RIP,r)
for a in(0x1ab260,0x1ab290,0x4d7dd0): mu.hook_add(UC_HOOK_CODE,h,begin=B+a-D,end=B+a-D)
def ps4(st,pr,rp):
    IN[:]=[pr,rp]; mu.mem_write(O+0x4bb4,struct.pack('<3i',*st)); sp=0x30008000-8; mu.mem_write(sp,struct.pack('<Q',0x30009000)); mu.reg_write(UC_X86_REG_RSP,sp); mu.reg_write(UC_X86_REG_RDI,O)
    mu.emu_start(B+0x2a47d0-D,0x30009000,count=20000); return struct.unpack('<3i',mu.mem_read(O+0x4bb4,12)),len(IN)>2
e=Emu(build17.final()); m=e.mu; m.mem_map(0x50000000,0x100000); W=0x50010000; J=[0,0]; SN=[]
FN={1:(0x2b6180,0x8d44,(0x14fb7c,0x1505c8,0x1505d8,0xf2d48)),2:(0xaa714c,0x2364,(0x8a2e98,0x8a38d0,0x8a38e0,0x84a104))}
def k(uc,a,s,u):
    for g,(f,o,(i,pr,rp,sn)) in FN.items():
        if a==pr: uc.reg_write(X[0],J[0])
        if a==rp: uc.reg_write(X[0],J[1])
        if a==sn: SN.append(1)
    uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
for g in FN:
    for a in FN[g][2]: m.hook_add(UC_HOOK_CODE,k,begin=a,end=a+3)
def sw(g,st,pr,rp):
    f,o,_=FN[g]; J[:]=[pr,rp]; SN.clear(); m.mem_write(W+o,struct.pack('<3i',*st)); w,=struct.unpack('<I',m.mem_read(f,4)); d=w&0x3ffffff; d-=(d>>25)<<26
    e.call(f+4*d,[W]); return struct.unpack('<3i',m.mem_read(W+o,12)),bool(SN)
q=struct.unpack('<Q',m.mem_read(0x1840a10,8))[0]; m.mem_write(q,b'\0'*8)
import json; K=json.load(open('/tmp/w/port/ps4_keys.json'))
n=bad=0; seen={1:set(),2:set()}
for g in(1,2):
    todo=[(0,0,0)]; seen[g].add((0,0,0))
    while todo:
        st=todo.pop()
        for b in(0x10,0x20,0x40,0x80):
            for pr,rp in((b,b),(0,b),(b,0)):
                a=sw(g,st,pr,rp); n+=1
                if g==1:
                    c=ps4(st,pr,rp)
                    if a!=c: bad+=1; print('differs',st,hex(b),pr>0,a,c) if bad<9 else 0
                assert 0<=a[0][0]<6 and 0<=a[0][1]<5 and 0<=a[0][2]<5,(st,a)
                if a[0] not in seen[g]: seen[g].add(a[0]); todo.append(a[0])
    keys=K['dqh%d'%g]; val={(r%6,c,r//6) for r in range(24) for c in range(5) if keys[r][c]!=' '}|{(0,0,4),(1,0,4)}
    print('DQH%d'%g,'keys',len(val),'reached',len(seen[g]),'empty cells reached',len(seen[g]-val),'keys never reached',sorted(val-seen[g]))
print('cases',n,'different from the PS4 program (DQH1)',bad)
