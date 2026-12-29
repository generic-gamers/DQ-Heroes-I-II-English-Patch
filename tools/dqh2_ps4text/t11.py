import sys,random,struct,pickle,emu,build17
from t10 import *
random.seed(3); hdr,rows=pickle.load(open('/tmp/w/tt_rows.pkl','rb')) if isinstance(pickle.load(open('/tmp/w/tt_rows.pkl','rb')),tuple) else (None,pickle.load(open('/tmp/w/tt_rows.pkl','rb')))
def en(r): return str(r[12] or '').replace('‘',"'").replace('’',"'")
T=sorted({en(r) for r in rows if r[1]=='DQ Heroes' and en(r) and '\\' not in en(r) and '{' not in en(r)})
print(len(T),'different DQH1 texts'); T=[t for t in T if 2<len(t)<=250 and t.isascii()]
e=E1(build17.final()); A=emu.OBJ; B=A+0x9000; bad=n=0; key=lambda d:[(tuple(round(v,2) for v in r),tuple(round(v,3) for v in u),c) for r,u,c in d]
samp=random.sample(T,min(700,len(T)))
for t in samp:
    c=random.choice([2,3,4,5,6,8,8,8,10,12,15,16]); al=random.choice([0,0,1,2,3]); N=min(470,len(t.encode())+4)
    if c>=len(t): continue
    e.quads(B,N); e.b1(B,t,N,0,al=al,y=300.); ref=key(e.d1(B,N))
    e.quads(A,c); e.b1(A,t,c,random.choice([0,1]),al=al,y=300.); got=key(e.d1(A,c)); n+=1
    if sorted(ref)!=sorted(got): bad+=1; print('DIFF',c,al,repr(t)[:80],len(ref),len(got)) if bad<6 else 0
print('texts longer than their box array:',n,'different from the full text:',bad)
# short texts unchanged against v1.22
o=E1(pickle.load(open('/tmp/w/base11a.pkl','rb'))); b2=0
for t in [t for t in T if len(t)<=16][:300]:
    r=[]
    for q in(o,e): q.quads(A,16); q.b1(A,t,16,1); r.append(key(q.d1(A,16)))
    b2+=r[0]!=r[1]
print('texts that fit, changed against v1.22:',b2)
# drawn in the middle of a rebuild / a copied window / leaving the game
F='Adventure Log'; e.quads(A,8); e.b1(A,F,8,1); ref=key(e.d1(A,8)); mu=e.mu; SP=0x40180000; e.st1(); mu.reg_write(UC_ARM64_REG_SP,SP)
for i,v in enumerate([ST1,A,e.text(F),8,1,0]): mu.reg_write(emu.X[i],v)
mu.reg_write(UC_ARM64_REG_S0,0); mu.reg_write(UC_ARM64_REG_LR,emu.RET); pc=0x158db4; cut=k=0
while True:
    mu.emu_start(pc,emu.RET,count=97); pc=mu.reg_read(UC_ARM64_REG_PC)
    if pc==emu.RET: break
    ctx=mu.context_save(); stk=bytes(mu.mem_read(SP-0x4000,0x4000)); k+=1; cut+=len(e.d1(A,8))<len(ref); mu.mem_write(SP-0x4000,stk); mu.context_restore(ctx)
print('drawn during a rebuild: %d of %d moments cut'%(cut,k))
e.mu.mem_write(B,bytes(e.mu.mem_read(A,8*0x48))); e.b1(B,'Camera Settings',8,1); same=key(e.d1(A,8))==ref; print('original after its copy was rebuilt: complete',same)
al0=e.allocs; mu.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR)),begin=0x14f6c8,end=0x14f6cb)
e.call(0xaa244,[0x1234]); mu.mem_write(emu.HEAP,b'\xcc'*e.allocsz); e.b1(A,F,8,1); ok=key(e.d1(A,8))==ref; print('after leaving DQH1: new storage',e.allocs-al0,'text complete',ok)
sys.exit(bool(bad or b2 or cut or not same or not ok or e.allocs-al0!=1))
