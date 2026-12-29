# enemy name bar: the extra letters must be there at every moment, whatever is drawn or rebuilt in between
import sys,struct,emu
from unicorn.arm64_const import *
import build17
def fresh(): 
    e=emu.Emu(build17.final()); return e
def name(e,a,cap,t=None,size=21.):
    return emu.letters(e,e.draw(a,cap)).replace('#','')[::2]
def build(e,a,t,cap,x=640.): e.setup(size=21.,x=x,y=80.); e.call(0x8af9dc,[emu.STATE,a,e.text(t),cap,1])
def main():
    bad=0; F='Knight aberrant'
    # 1. drawn in the middle of a rebuild (draw thread runs while the text is set again)
    e=fresh(); A=emu.OBJ; e.quads(A,10); build(e,A,F,10); assert name(e,A,10)==F,name(e,A,10)
    mu=e.mu; cuts=n=0; e.setup(size=21.,x=640.,y=80.)
    SP=0x40180000; mu.reg_write(UC_ARM64_REG_SP,SP)
    for i,v in enumerate([emu.STATE,A,e.text(F),10,1]): mu.reg_write(emu.X[i],v)
    mu.reg_write(UC_ARM64_REG_S0,0); mu.reg_write(UC_ARM64_REG_LR,emu.RET); pc=0x8af9dc; steps=0
    while pc!=emu.RET:
        mu.emu_start(pc,emu.RET,count=97); pc=mu.reg_read(UC_ARM64_REG_PC); steps+=1
        if pc==emu.RET: break
        ctx=mu.context_save(); stk=bytes(mu.mem_read(SP-0x4000,0x4000))
        g=name(e,A,10); n+=1; cuts+= g!=F
        mu.mem_write(SP-0x4000,stk); mu.context_restore(ctx)
    print('1. drawn during a rebuild: %d of %d moments cut'%(cuts,n)); bad+=cuts
    # 2. a copy of the widget is given another text
    e=fresh(); B=A+0x8000; e.quads(A,10); e.quads(B,10); build(e,A,F,10); e.mu.mem_write(B,bytes(e.mu.mem_read(A,0x2d0)))
    build(e,B,'Skeleton soldier',10); a,b=name(e,A,10),name(e,B,10); print('2. after a copy was rebuilt:',repr(a),repr(b)); bad+= a!=F or b!='Skeleton soldier'
    build(e,B,'Run',10); a,b=name(e,A,10),name(e,B,10); print('   copy set to a short text:',repr(a),repr(b)); bad+= a!=F or b.strip()[:3]!='Run'
    # 3. leaving DQH2 destroys its heap; the storage must be allocated again
    if 'entry_free' in build17.SYM:
        n0=e.allocs; e.mu.hook_add(4,lambda uc,a,s,u:uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(UC_ARM64_REG_LR)),begin=0xadf780,end=0xadf783)
        assert struct.unpack('<I',e.mu.mem_read(0x7ba424,4))[0]>>26==0x25
        e.call(0x7ba424,[],lr=0x7ba428); e.mu.mem_write(emu.HEAP,b'\xcc'*e.allocsz); build(e,A,F,10); print('3. after the heap was destroyed:',repr(name(e,A,10)),'allocations',n0,'->',e.allocs); bad+= e.allocs!=n0+1 or name(e,A,10)!=F
    else: print('3. heap teardown is not handled'); bad+=1
    print('FAILED' if bad else 'ok'); return bad
if __name__=='__main__': sys.exit(bool(main()))
