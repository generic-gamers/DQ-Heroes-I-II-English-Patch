import struct,zlib,json,glob,io
from PIL import Image
P='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/data/'
M=json.load(open(P+'manifest.json'))
def kt(d):
    ch,n,t=struct.unpack_from('<III',d); sz=struct.unpack_from('<%dI'%n,d,12); p=12+4*n; out=b''
    for s in sz:
        p=(p+127)&~127; c=d[p:p+s]; 
        if len(c)>4 and struct.unpack_from('<I',c)[0]==s-4:
            c=zlib.decompress(c[4:])
        out+=c; p+=s
    assert len(out)==t,(len(out),t); return out
def entry(game,k):
    idx=open(P+game+'.idx','rb').read(); off,sz,csz,fl=struct.unpack_from('<4Q',idx,32*k); base=M[game]['orig_bin_size']
    if off<base: return None
    add=b''.join(open(f,'rb').read() for f in sorted(glob.glob(P+game+'.add.0*')))
    d=add[off-base:off-base+(csz or sz)]; return kt(d) if fl&1 or csz<sz else d
import sys; sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib')
import g1t
def tex(d,ti):
    i=g1t.tex_info(d,ti); w,h,t=i['w'],i['h'],i['type']
    n=w*h*(4 if t==1 else 1) if t!=0x59 else w*h//2; b=d[i['data']:i['data']+n]
    if t==1: return Image.frombytes('RGBA',(w,h),b)
    return Image.frombytes('RGBA',(w,h),b,'bcn',(3 if t==0x5b else 1,)) 
