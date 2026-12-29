import re,struct,bisect,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('/tmp/w/gap.py').read().replace("print('=== SOME","print('=== SOME"))
g64=lambda v:v&0xffffffffffffffff
ST='ST'
def swcalls(fn,end):
    X={};Sx={};M={};out=[];CM={}
    fl=lambda v: None if not isinstance(v,int) else round(struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0],3)
    def r(n):
        if n in('wzr','xzr'): return 0
        return X.get(n[1:])
    a=fn
    while a<end:
        i=dis(a)
        if not i: a+=4; continue
        m=i.mnemonic; o=[x.strip() for x in re.split(r',(?![^\[]*\])',i.op_str)]
        try:
            if m in('mov','movz') and o[0][0] in 'wx':
                if o[1].startswith('#'):
                    v=int(o[1][1:],0); 
                    if len(o)>2: v<<=int(o[2].split('#')[1])
                    X[o[0][1:]]=g64(v)
                else: X[o[0][1:]]=r(o[1])
            elif m=='movk':
                v=X.get(o[0][1:]); s=int(o[2].split('#')[1]) if len(o)>2 else 0
                X[o[0][1:]]=v&~(0xffff<<s)|int(o[1][1:],0)<<s if isinstance(v,int) else None
            elif m=='orr' and o[1] in('wzr','xzr') and o[2].startswith('#'): X[o[0][1:]]=int(o[2][1:],0)
            elif m in('adrp','adr'): X[o[0][1:]]=int(o[1][1:],0)
            elif m in('add','sub') and o[0][0] in 'wx':
                b=r(o[1]); c=int(o[2][1:],0) if o[2].startswith('#') else r(o[2])
                if len(o)>3 and c is not None and 'lsl' in o[3] and isinstance(c,int): c<<=int(o[3].split('#')[1])
                if m=='sub' and isinstance(c,int): c=-c
                if isinstance(b,int) and isinstance(c,int): v=b+c
                elif isinstance(c,int) and isinstance(b,tuple): v=(b[0],b[1]+c)
                elif isinstance(b,int) and isinstance(c,tuple): v=(c[0],c[1]+b)
                elif isinstance(c,int) and b is None and o[1] not in('sp','x29') and c>=0x27000 and c<0x28000: v=(ST,c)
                elif isinstance(b,int) and c is None and 0x27000<=b<0x28000: v=(ST,b)
                else: v=None
                X[o[0][1:]]=v
            elif m in('str','stur','strb','strh','stp','ldr','ldur','ldrb','ldp'):
                mem=o[-1]; n=1 if m not in('stp','ldp') else 2
                g=re.match(r'\[(\w+)(?:, (#-?\w+|\w+)(?:, .*)?)?\]',mem)
                base=g.group(1); off=g.group(2)
                key=None
                if base in('sp','x29'): key=(base,int(off[1:],0) if off else 0)
                else:
                    b=X.get(base[1:]); c=int(off[1:],0) if off and off[0]=='#' else (X.get(off[1:]) if off else 0)
                    if isinstance(b,tuple) and isinstance(c,int): key=(ST,b[1]+c)
                    elif isinstance(b,int) and isinstance(c,int): key=('abs',b+c)
                    elif isinstance(c,int) and 0x27000<=c<0x28000: key=(ST,c)
                    elif isinstance(b,int) and 0x27000<=b<0x28000: key=(ST,b)
                sz={'x':8,'d':8,'q':16}.get(o[0][0],4)
                for k in range(n):
                    kk=(key[0],key[1]+k*sz) if key else None
                    if m.startswith('st'):
                        if kk: M[kk]=(Sx.get(o[k][1:]) if o[k][0] in 'sdq' else r(o[k]))
                    else:
                        if kk and kk[0]=='abs' and o[k][0]=='s': v=struct.unpack_from('<I',im,kk[1])[0] if kk[1]<len(im) else None
                        else: v=M.get(kk) if kk else None
                        (Sx if o[k][0] in 'sdq' else X)[o[k][1:]]=v
            elif m=='fmov' and o[0][0]=='s':
                if o[1]=='wzr': Sx[o[0][1:]]=0
                elif o[1][0]=='#': Sx[o[0][1:]]=struct.unpack('<I',struct.pack('<f',float(o[1][1:])))[0]
                elif o[1][0]=='w': Sx[o[0][1:]]=r(o[1])
                elif o[1][0]=='s': Sx[o[0][1:]]=Sx.get(o[1][1:])
            elif m=='mov' and o[0][0]=='v': Sx[o[0].split('.')[0][1:]]=Sx.get(o[1].split('.')[0][1:])
            elif m in('bl','b') and o[0].startswith('#') and int(o[0][1:],0) in(0x8af9dc,0x8c1080):
                f=lambda k:fl(M.get((ST,k)))
                out.append((a,X.get('3'),fl(Sx.get('0')) if Sx.get('0') is not None else '?',f(0x27e54),f(0x27e5c),M.get((ST,0x27e84)),M.get((ST,0x27e88)),X.get('1')))
                for k in('0','1'): Sx.pop(k,None)
                for k in map(str,range(0,19)): X.pop(k,None)
            elif m=='bl':
                for k in map(str,range(0,19)): X.pop(k,None)
                for k in map(str,range(0,8)): Sx.pop(k,None)
            elif o and o[0][:1]=='s' and re.match(r's\d+$',o[0]): Sx[o[0][1:]]=None
            elif o and re.match(r'[wx]\d+$',o[0]) and m not in('cmp','cbz','cbnz','tbz','tbnz','tst'): X[o[0][1:]]=None
        except Exception as e: pass
        a+=4
    return out
def pscalls(fn,end):
    i=bisect.bisect_left(A,fn); out=[]; inf={}
    regs={}
    while A[i]<end:
        a,m,o=pi[i]
        g=re.search(r'\+ 0x(28[89][0-9a-f]{2})\], (0x[0-9a-f]+|\d+)$',o)
        if g and m.startswith('mov'): inf[g.group(1)]=int(g.group(2),0)
        g=re.match(r'ecx, (0x[0-9a-f]+|\d+)$',o)
        if g and m=='mov': inf['cap']=int(g.group(1),0)
        if m in('call','jmp') and o in('0x8a8970','0x8bb620'):
            v=next(x[2] for x in P if x[0]==a); q=lambda k: round(struct.unpack('<f',struct.pack('<I',inf[k]))[0],2) if k in inf else None
            out.append((a,inf.get('cap'),v,q('288dc'),inf.get('28914'),inf.get('2890c'),inf.get('28910'),o[-4:])); inf={}
        i+=1
    return out
if __name__=='__main__':
    import sys
    fns=[]
    for r in allzero+some:
        k=(allp[bisect.bisect_right(allp,int(r[0],16))-1],int(r[3],16))
        if k not in fns: fns.append(k)
    nx=lambda L,x:L[bisect.bisect_right(L,x)] 
    for p,s in fns:
        e=min(nx(S_,s),s+0x4000)
        print(f'### PS4 {p:#x} <-> SW {s:#x}')
        for c in pscalls(p,nx(allp,p)): print('   PS4',hex(c[0]),'cap',c[1],'(/9=%s)'%(c[1]/9 if c[1] else None),'MAXW',c[2],'font',c[3],'al',c[5],c[6],c[7])
        for c in swcalls(s,e): print('   SW ',hex(c[0]),'cap',c[1],'MAXW',c[2],'font',c[3],c[4],'al',c[5],c[6])
