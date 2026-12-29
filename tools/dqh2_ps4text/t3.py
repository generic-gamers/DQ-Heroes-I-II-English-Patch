from emu import *; from t2 import und,dialogue
import pickle,random,re,ctypes
new=build17.final(); A=0x31310000; e=Emu(new)
def rows(d,L):
    r={}
    for (q,u,c),ch in list(zip(d,L))[::2]: r.setdefault(round(q[1]),[]).append((q[0],ch,q[2]))
    return ['%4d..%4d |%s'%(min(x[0] for x in v),max(x[2] for x in v),''.join(c for _,c,_ in v)) for y,v in sorted(r.items())]
print('--- description window 450 px, 4 lines (cap 60)')
s="Deals damage to a single enemy and has a chance of\nlowering its defence. The more tension you have,\nthe greater the chance, and the longer the effect lasts."
for al in (0,1):
    e.setup(size=30.0,spc=12.0,al=al,x=300.0); e.quads(A,60); n=e.call(0x8af9dc,[STATE,A,e.text(s),60,0],lr=0x8f115c)
    print(' align',al); [print('  ',x) for x in rows(e.draw(A,60),letters(e,e.draws))]
    print('   state restored:',e.rf(STATE+0x27e54))
print('--- 330 px, 2 lines -> letters narrow')
e.setup(size=30.0); e.quads(A,30); e.call(0x8af9dc,[STATE,A,e.text("Raises the attack of the whole party for a short while"),30,0],lr=0x982ddc)
d=e.draw(A,30); [print('  ',x) for x in rows(d,letters(e,d))]; print('   letter width',sorted(set(round(r[2]-r[0]) for r,u,c in d)))
print('--- moving and fading: shift the box by 50,20 and set alpha 0x40 on its own 8 letters')
e.setup(); e.quads(A,8); e.call(0x8af9dc,[STATE,A,e.text('Ingredients'),8,0]); a0=e.draw(A,8)
for i in range(8):
    q=bytearray(e.mu.mem_read(A+i*0x48,0x48)); f=list(struct.unpack('<4f',q[0x28:0x38])); f=[f[0]+50,f[1]+20,f[2]+50,f[3]+20]; q[0x28:0x38]=struct.pack('<4f',*f); q[0x3f]=0x40; e.mu.mem_write(A+i*0x48,bytes(q))
a1=e.draw(A,8); print('  offsets',set((round(q[0][0]-p[0][0]),round(q[0][1]-p[0][1])) for p,q in zip(a0,a1)),'alpha of last letter',hex(a1[-1][2]>>24))
for i in range(8): fl=struct.unpack('<I',e.mu.mem_read(A+i*0x48+8,4))[0]; e.mu.mem_write(A+i*0x48+8,struct.pack('<I',fl|0x80))
print('  hidden box draws',len(e.draw(A,8)),'letters')
print('--- short text after long text in the same box:',end=' '); e.setup(); e.call(0x8af9dc,[STATE,A,e.text('OK'),8,0]); print(und(letters(e,e.draw(A,8))))
print('--- 90 boxes alive at once'); bad=0
for k in range(90): e.setup(x=10.0*k); e.quads(0x31330000+k*0x300,8); e.call(0x8af9dc,[STATE,0x31330000+k*0x300,e.text('Accessories %02d'%k),8,0])
for k in range(90): bad+= und(letters(e,e.draw(0x31330000+k*0x300,8)))!='Accessories %02d'%k
print('  wrong',bad,'allocations',e.allocs)
print('--- 110 boxes (more than fit): oldest fall back to a cut label, never garbage')
for k in range(110): e.setup(x=10.0*k); e.quads(0x31330000+k*0x300,8); e.call(0x8af9dc,[STATE,0x31330000+k*0x300,e.text('Accessories %02d'%k),8,0])
r=[und(letters(e,e.draw(0x31330000+k*0x300,8))) for k in range(110)]; print('  ',sum(x=='Accessories %02d'%k for k,x in enumerate(r)),'full,',sum(x=='Accessor' for x in r),'cut, other',[x for k,x in enumerate(r) if x not in('Accessor','Accessories %02d'%k)])
