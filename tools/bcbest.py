# SPDX-License-Identifier: GPL-3.0-or-later
"""BC1/BC3 with the smallest error: blocks of the original game texture are kept where they already show the wanted picture; the rest is the better one of quicktex (pip install quicktex) and etcpak."""
import numpy as np,etcpak; from PIL import Image
import texture2ddecoder as td, quicktex; from quicktex.s3tc.bc1 import BC1Encoder; from quicktex.s3tc.bc3 import BC3Encoder
from bleed import bleed
def dec(b,w,h,n): return np.frombuffer((td.decode_bc1 if n==8 else td.decode_bc3)(b,w,h),np.uint8).reshape(h,w,4)[...,[2,1,0,3]]
def err(a,b,n):
    a=a.astype(np.float32); b=b.astype(np.float32); h,w=a.shape[:2]
    if n==8: d=((a[...,:3]-b[...,:3])**2).sum(-1)
    else: d=((a[...,:3]*a[...,3:]-b[...,:3]*b[...,3:])**2).sum(-1)/65025+3*(a[...,3]-b[...,3])**2      # colour as seen (times opacity) and the opacity itself
    return d.reshape(h//4,4,w//4,4).sum((1,3)).reshape(-1)
def encode(a,typ,orig=None,level=12):
    """a = RGBA picture, typ 0x59 or 0x5b, orig = data of the original texture. Returns the texture data and the share of kept blocks."""
    n=8 if typ==0x59 else 16; h,w=a.shape[:2]; s=np.ascontiguousarray(a if n==8 else bleed(a.copy())); q=s.copy()
    if n==8: q[...,3]=255
    C=[(etcpak.compress_bc1 if n==8 else etcpak.compress_bc3)(s.tobytes(),w,h),(BC1Encoder(level) if n==8 else BC3Encoder(level)).encode(quicktex.RawTexture.frombytes(q.tobytes(),w,h)).tobytes()]; keep=0.
    B=[np.frombuffer(c,np.uint8)[:w*h*n//16].reshape(-1,n) for c in C]; E=[err(a,dec(c,w,h,n),n) for c in C]; out=np.where((E[1]<E[0])[:,None],B[1],B[0]); e=np.minimum(*E)
    if orig is not None: eo=err(a,dec(bytes(orig),w,h,n),n); k=eo<=np.maximum(e,48); out=np.where(k[:,None],np.frombuffer(bytes(orig),np.uint8).reshape(-1,n),out); e=np.where(k,eo,e); keep=float(k.mean())
    return out.tobytes(),keep,float(np.sqrt(e.max()/16))
