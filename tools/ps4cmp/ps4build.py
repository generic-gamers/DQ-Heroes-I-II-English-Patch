# Runs the PS4 DQH1 text builder itself (0x197d50 in ps41/n1 addresses, CUSA02769 eboot) in a CPU emulator, to see where the PS4 breaks the lines of a text.
import sys,struct; sys.path[:0]=['/tmp/w']
from ps4seg import E,rels
from unicorn import *
from unicorn.x86_const import *
p=E(1); R=rels(p); D=0x3c90; B=0x10000000
mu=Uc(UC_ARCH_X86,UC_MODE_64); hi=max(a+n for a,n,o,t in p.L if t in(1,0x61000010)); mu.mem_map(B,(hi+0x1fffff)&~0xfffff)
for a,n,o,t in p.L:
    if t in(1,0x61000010): mu.mem_write(B+a,p.d[o:o+n])
for a,v in R.items(): mu.mem_write(B+a,struct.pack('<Q',B+v))
mu.mem_map(0,0x10000); mu.mem_map(0x20000000,0x200000); mu.mem_map(0x30000000,0x100000)
ST=0x20000000; QD=0x20010000; TX=0x20100000; SP=0x300f0000; END=0x300f8000
g=mu.reg_read; X=dict(di=UC_X86_REG_RDI,si=UC_X86_REG_RSI,dx=UC_X86_REG_RDX,ax=UC_X86_REG_RAX,sp=UC_X86_REG_RSP,ip=UC_X86_REG_RIP)
unk={}
def cs(a): 
    b=b''
    while 1:
        c=bytes(mu.mem_read(a+len(b),1))
        if c==b'\0': return b
        b+=c
def plt(uc,a,s,u):
    a=a-B+D; di,si,dx=g(X['di']),g(X['si']),g(X['dx']); ret=di
    if a==0x943260: mu.mem_write(di,bytes([si&255])*(dx&0xffffffff))
    elif a==0x9433c0: t=cs(si)[:dx]; mu.mem_write(di,(t+b'\0'*dx)[:dx])
    elif a==0x9432d0: mu.mem_write(di,bytes(mu.mem_read(si,dx))) if dx else None
    elif a==0x9433e0: mu.mem_write(di,cs(si)+b'\0')
    else: unk[hex(a)]=unk.get(hex(a),0)+1; ret=0
    mu.reg_write(X['ax'],ret); sp=g(X['sp']); r,=struct.unpack('<Q',mu.mem_read(sp,8)); mu.reg_write(X['sp'],sp+8); mu.reg_write(X['ip'],r)
mu.hook_add(UC_HOOK_CODE,plt,begin=B+0x943220-D,end=B+0x944000-D)
# Unicorn's x86 core treats three-operand AVX instructions as two-operand SSE ones: the scalar and packed float operations are done here instead
import pickle,re
_XR={'xmm%d'%k:globals()['UC_X86_REG_XMM%d'%k] for k in range(16)}; _GR={r:globals()['UC_X86_REG_'+r.upper()] for r in('rax','rbx','rcx','rdx','rsi','rdi','rbp','rsp','r8','r9','r10','r11','r12','r13','r14','r15')}
_AV={}
import math
for a,sz,m,o in pickle.load(open('/tmp/w/d1ps4_ins.pkl','rb')):
    if 0x195000<=a<0x19e000 and m in('vaddss','vsubss','vmulss','vdivss','vmaxss','vminss','vaddps','vsubps','vmulps','vxorps') and len(o.split(', '))==3: _AV[a]=(sz,m[1:],o.split(', '))
def _avx(uc,a,sz,u):
    k=a-B+D; t=_AV.get(k)
    if not t: return
    n,m,(d,x,y)=t; X1=g(_XR[x]).to_bytes(16,'little')
    if y in _XR: Y=g(_XR[y]).to_bytes(16,'little')
    else:
        w=4 if m.endswith('ss') else 16; e=y[y.index('[')+1:-1].replace(' ',''); v=0
        for q in re.findall(r'[+-]?[^+-]+',e):
            sg=-1 if q[0]=='-' else 1; q=q.lstrip('+-')
            if '*' in q: r,c=q.split('*'); v+=sg*g(_GR[r])*int(c)
            elif q=='rip': v+=a+n
            elif q in _GR: v+=sg*g(_GR[q])
            else: v+=sg*int(q,0)
        Y=bytes(mu.mem_read(v,w)).ljust(16,b'\0')
    if m=='xorps': R_=bytes(i^j for i,j in zip(X1,Y))
    else:
        A=struct.unpack('<4f',X1); C_=struct.unpack('<4f',Y); f={'add':lambda i,j:i+j,'sub':lambda i,j:i-j,'mul':lambda i,j:i*j,'div':lambda i,j:i/j if j else math.inf,'max':max,'min':min}[m[:3]]
        N=1 if m.endswith('ss') else 4; R_=struct.pack('<%df'%N,*[f(A[i],C_[i]) for i in range(N)])+X1[4*N:]
    mu.reg_write(_XR[d],int.from_bytes(R_,'little')); mu.reg_write(X['ip'],a+n)
mu.hook_add(UC_HOOK_CODE,_avx,begin=B+0x195000-D,end=B+0x19e000-D)
def call(f,di,si,dx,cx=0,r8=0,r9=0):
    mu.reg_write(X['di'],di); mu.reg_write(X['si'],si); mu.reg_write(X['dx'],dx); mu.reg_write(UC_X86_REG_RCX,cx); mu.reg_write(UC_X86_REG_R8,r8); mu.reg_write(UC_X86_REG_R9,r9)
    for r in(UC_X86_REG_XMM0,UC_X86_REG_XMM1): mu.reg_write(r,0)
    sp=SP-8; mu.mem_write(sp,struct.pack('<Q',END)); mu.reg_write(X['sp'],sp); mu.emu_start(B+f-D,END,count=30000000); return g(X['ax'])&0xffffffff
def build(t,size,width,spacing,cap=540,lang=0):
    """t = bytes (UTF-8 with the game's escape codes); returns (number of quads, [(x0,y0,..) of every quad])"""
    mu.mem_write(ST,b'\0'*0x800); mu.mem_write(QD,b'\0'*(0x48*(cap+2))); mu.mem_write(TX,t+b'\0'*8); mu.mem_write(TX+0x8000,struct.pack('<4f',100.,100.,size,size))
    call(0x195bc0,ST,TX+0x8000,TX+0x8008,0x24,0xf)
    mu.mem_write(ST+0x24,struct.pack('<2f',spacing,width)); mu.mem_write(ST+0x48,b'\1'); mu.mem_write(ST+0x68,struct.pack('<I',lang))
    n=call(0x197d50,ST,QD,TX,cap); return n,[bytes(mu.mem_read(QD+0x48*k,0x48)) for k in range(n)]
def lines(t,size,width,spacing,**k):
    """number of letters of each line, by the y positions"""
    n,q=build(t,size,width,spacing,**k); L={}
    for x in q:
        f=struct.unpack_from('<4f',x,0x28); L.setdefault(round(f[1],1),[]).append(f[0])
    return [len(v) for y,v in sorted(L.items())],sorted(L)
if __name__=='__main__':
    t=(sys.argv[1] if len(sys.argv)>1 else 'Nonsense! We could hardly leave your home to be ravaged by the rampaging hordes! Besides, our work is barely begun\\eMUwe have yet to free the town, much less find your father!').replace('\\e','\x1b').encode()
    print(lines(t,32.,992.,8.),unk)
