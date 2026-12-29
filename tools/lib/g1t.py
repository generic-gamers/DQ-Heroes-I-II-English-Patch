# SPDX-License-Identifier: GPL-3.0-or-later
import struct, numpy as np, texture2ddecoder as T
from PIL import Image
BC={0x59:('bc1',8),0x5b:('bc3',16),0x5d:('bc5',16),0x5e:('bc6',16),0x5f:('bc7',16),0x06:('bc1',8),0x08:('bc3',16),
    0x60:('bc1',8),0x62:('bc3',16),0x64:('bc5',16),0x65:('bc6',16),0x66:('bc7',16)}
RGBA={0x00:4,0x01:4,0x09:4,0x0a:4}
TILED={0x60,0x62,0x64,0x65,0x66,0x09,0x0a}
def header(d):
    mg,ver,tot,hs,nb,plat,xs=struct.unpack_from('<4s4sIIIII',d,0)
    offs=struct.unpack_from(f'<{nb}I',d,hs)
    return plat,[hs+o for o in offs]
def tex_info(d,i):
    plat,offs=header(d); o=offs[i]; b=d[o:o+8]
    mips=b[0]>>4; z=b[0]&15; t=b[1]; w=1<<(b[2]&15); h=1<<(b[2]>>4)
    p=o+8; ext=struct.unpack_from('<I',d,p)[0]
    if ext in (12,16,20,24) :
        if ext>=16: 
            ww,hh=struct.unpack_from('<II',d,p+12) if ext>=20 else (struct.unpack_from('<I',d,p+12)[0],h)
            if 0<ww<=16384: w=ww
            if ext>=20 and 0<hh<=16384: h=hh
        p+=ext
    return dict(plat=plat,type=t,w=w,h=h,mips=mips,data=p)
def untile(buf, wel, hel, bpe):
    # PS4: reverse morton on 8x8 tiles of elements
    n=wel*hel; a=np.frombuffer(buf[:n*bpe],dtype=np.uint8).reshape(n,bpe)
    i=np.arange(n); m=i&63
    def defl(x):
        x=x&0x55555555; x=(x|(x>>1))&0x33333333; x=(x|(x>>2))&0x0F0F0F0F; x=(x|(x>>4))&0x00FF00FF; return (x|(x>>8))&0xFFFF
    x=defl(m>>1)+((i//64)%(wel//8))*8; y=defl(m)+((i//64)//(wel//8))*8
    out=np.zeros_like(a); out[y*wel+x]=a
    return out.tobytes()
def decode(d,i):
    ti=tex_info(d,i); t,w,h=ti['type'],ti['w'],ti['h']; p=ti['data']
    if t in BC:
        kind,bpb=BC[t]; bw,bh=max(1,w//4),max(1,h//4); size=bw*bh*bpb; raw=d[p:p+size]
        if t in TILED and bw>=16 and bh>=8:
            raw=untile(raw,bw//2,bh,bpb*2)
        fn={'bc1':T.decode_bc1,'bc3':T.decode_bc3,'bc5':T.decode_bc5,'bc6':T.decode_bc6,'bc7':T.decode_bc7}[kind]
        img=Image.frombytes('RGBA',(w,h),fn(raw,w,h),'raw','BGRA')
    elif t in RGBA:
        size=w*h*4; raw=d[p:p+size]
        if t in TILED and w>=16 and h>=8: raw=untile(raw,w//2,h,8)
        img=Image.frombytes('RGBA',(w,h),raw)
    else: return None,ti
    return img,ti
