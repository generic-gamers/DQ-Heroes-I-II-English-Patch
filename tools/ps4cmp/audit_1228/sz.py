import sys,struct,re; sys.path.insert(0,'/tmp/w/sub'); from fd import *
import a64
from capstone.arm64 import *
fl=lambda v: struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0]
def f32(a): return struct.unpack_from('<I',img,a)[0] if a+4<=len(img) else 0
def state(call,back=0x600):
    s=max(a64.fstart(call),0); W={};S={};P={};X={};ST={}; 
    for i in C.disasm(img[s:call],s):
        o=i.op_str;m=i.mnemonic;p=o.split(', ')
        def g(r):
            if r in('wzr','xzr'): return 0
            return W.get(r) if r[0]=='w' else S.get(r) if r[0]=='s' else X.get(r)
        if m=='adrp': P[p[0]]=int(p[1][1:],16)
        elif m=='mov' and '#' in o and p[0][0]=='w': W[p[0]]=int(p[1][1:],0)&0xffffffff
        elif m=='mov' and '#' in o and p[0][0]=='x': X[p[0]]=int(p[1][1:],0)&(1<<64)-1
        elif m=='movk' and p[0][0]=='x' and p[0] in X:
            sh=int(p[2].split('#')[1]) if len(p)>2 else 0; X[p[0]]=X[p[0]]&~(0xffff<<sh)|int(p[1][1:],16)<<sh
        elif m in('add','sub') and p[0][0]=='w' and p[1] in W and len(p)>2 and p[2].startswith('#'):
            v=int(p[2][1:],0)<<(12 if 'lsl #12' in o else 0); W[p[0]]=(W[p[1]]+(v if m=='add' else -v))&0xffffffff
        elif m=='fmov' and p[0][0]=='s' and '#' in o: S[p[0]]=struct.unpack('<I',struct.pack('<f',float(p[1][1:])))[0]
        elif m=='ldr' and p[0][0]=='s':
            k=re.match(r's\d+, \[(x\d+), #(0x[0-9a-f]+)\]',o); S[p[0]]=f32(P[k.group(1)]+int(k.group(2),16)) if k and k.group(1) in P else None
        elif m in('str','stp','stur'):
            k=re.search(r'\[(x\d+)(?:, #(0x[0-9a-f]+|\d+))?\]',o)
            if k:
                off=int(k.group(2) or '0',0); regs=[q for q in p if re.match(r'[wsx]\d+$|[wx]zr$',q)]
                regs=p[:1 if m!='stp' else 2]
                for r in regs:
                    v=g(r); n=8 if r[0]=='x' else 4
                    if n==8: ST[(k.group(1),off)]=(v&0xffffffff) if v is not None else None; ST[(k.group(1),off+4)]=(v>>32) if v is not None else None
                    else: ST[(k.group(1),off)]=v
                    off+=n
        if m=='bl':
            for r in list(W): 
                if int(r[1:])<19: W.pop(r)
    return ST
def rep_(call):
    ST=state(call); out={}
    # window-state base = register with offsets 0x10,0x28,0x38 all present
    regs={k[0] for k in ST}
    for r in regs:
        if (r,0x10) in ST and (r,0x4c) in ST: out[r]=tuple(None if ST.get((r,o)) is None else round(fl(ST[(r,o)]),3) for o in(0x10,0x14,0x24,0x28))
    return out
if __name__=='__main__':
    import re as _r
    t=open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/namefmt/wrap1.c').read().split('const unsigned maxw')[0]
    for x,w in _r.findall(r'S\((0x[0-9a-f]+), *(\d+)\)',t):
        c=int(x,16)-4
        print(hex(c),w,rep_(c))
