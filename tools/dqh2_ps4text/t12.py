# every enemy and boss name of both games. DQH2: through the real boss bar routine 0xaca098. DQH1: every array size its text calls use
import sys,struct,pickle,emu,build17,unicodedata
from collections import Counter
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *
from t10 import E1,ST1
MAP=getattr(__import__('t12map'),'MAP')
conv=lambda t:''.join(MAP.get(c,c) for c in t.replace('’',"'").replace('‘',"'"))
r=pickle.load(open('/tmp/w/tt_rows.pkl','rb')); rows=r[1] if isinstance(r,tuple) else r
N2=sorted({str(x[12]) for x in rows if x[1]=='DQ Heroes II' and x[5] in('5','43') and x[2]=='Enemy Data' and x[12]})
N1=sorted({str(x[12]) for x in rows if x[1]=='DQ Heroes' and x[3]=='Monster & boss names' and x[12]})
rnd=lambda d:Counter((tuple(round(v,2) for v in r),tuple(round(v,3) for v in u),c) for r,u,c in d)
W=emu.OBJ; ARG=0x31090000; POS=0x31091000; REF=emu.OBJ+0x20000; SP=0x40180000
def bar(e,t):
    e.mu.mem_write(ARG,b'\0'*0x100); e.mu.mem_write(ARG+8,struct.pack('<Q',e.text(conv(t)))); e.mu.mem_write(POS,struct.pack('<2f',760.,36.))
    return [W,ARG,POS,0,0]
def main():
    e=emu.Emu(build17.final()); mu=e.mu; seen=[]
    def stub(uc,a,s,u): uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR))
    for a in (0xac5480,0xac5750): mu.hook_add(UC_HOOK_CODE,stub,begin=a,end=a+3)      # the gauge itself, no text
    caps=[]; mu.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:caps.append((uc.reg_read(emu.X[1])-W,uc.reg_read(emu.X[3]))),begin=0x8af9dc,end=0x8af9df)
    bad=cut=mom=wide=0; by=[0,0]; e.quads(W+0x498,10)
    for t in N2:
        e.setup(); e.call(0xaca098,bar(e,t)); assert caps[-1]==(0x498,10),caps[-1]
        got=rnd(e.draw(W+0x498,10)); x2=max(r[2] for r,u,c in got)
        # reference: same state, room for 60 letters
        e.quads(REF,60); st=bytes(mu.mem_read(emu.STATE+0x27e40,0x190))
        mu.hook_add; e.setup(); 
        h=mu.hook_add(UC_HOOK_CODE,lambda uc,a,s,u:(uc.reg_write(emu.X[1],REF),uc.reg_write(emu.X[3],60)),begin=0xaca42c,end=0xaca42f)
        e.call(0xaca098,bar(e,t)); mu.hook_del(h); ref=rnd(e.draw(REF,60))
        ref=Counter({k:v for k,v in ref.items() if k[1][:2]!=(0.0,0.0)}); g2=Counter({k:v for k,v in got.items() if k[1][:2]!=(0.0,0.0)})   # without the blanks that pad the array
        if ref!=g2:
            # the array is padded with blanks when there is room (w4=1): compare without blanks
            d1=ref-g2; d2=g2-ref; bad+=1
            if bad<6: print('  DIFF',t,sum(ref.values()),sum(g2.values()),list(d1.items())[:2],list(d2.items())[:2])
        wide=max(wide,x2)
        # drawn at moments during the refresh
        full=sum(got.values()); mu.reg_write(UC_ARM64_REG_SP,SP); e.setup()
        for i,v in enumerate(bar(e,t)): mu.reg_write(emu.X[i],v)
        mu.reg_write(UC_ARM64_REG_LR,emu.RET); pc=0xaca098
        while True:
            mu.emu_start(pc,emu.RET,count=701); pc=mu.reg_read(UC_ARM64_REG_PC)
            if pc==emu.RET: break
            ctx=mu.context_save(); stk=bytes(mu.mem_read(SP-0x4000,0x4000)); mom+=1; z=sum(rnd(e.draw(W+0x498,10)).values())<full; cut+=z; by[len(t)>10]+=z; mu.mem_write(SP-0x4000,stk); mu.context_restore(ctx)
    print('DQH2 boss bar: %d names, %d longer than its 10 letters, incomplete: %d; drawn during the refresh: %d of %d moments cut; right edge at most %d of 1920'%(len(N2),sum(len(t)>10 for t in N2),bad,cut,mom,wide))
    print('   cut moments: names that fit in 10 letters %d, longer names %d'%tuple(by))
    f=E1(build17.final()); A=emu.OBJ; B=A+0x9000; b1=n=0
    for t in N1:
        s=conv(t); f.quads(B,60); f.b1(B,s,60,0,y=300.); ref=rnd(f.d1(B,60))
        for c in (3,4,5,6,7,8,9,10,12,13,15,16):
            if c>=len(t): continue
            f.quads(A,c); f.b1(A,s,c,1,y=300.); n+=1; b1+=rnd(f.d1(A,c))!=ref
    print('DQH1: %d names, %d name/array size combinations, incomplete: %d'%(len(N1),n,b1)); return bad+cut+b1
if __name__=='__main__': sys.exit(bool(main()))
