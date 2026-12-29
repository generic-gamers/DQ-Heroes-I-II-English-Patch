# SPDX-License-Identifier: GPL-3.0-or-later
"""Rounded sans lettering of the DQ Heroes HUD labels, drawn at 8x and reduced."""
import numpy as np,cv2
from PIL import Image,ImageFont,ImageDraw
Z=8
def sdf(m): m=(m>.5).astype(np.uint8); return cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)
def word(font,text,cap,sx,weight=0.,rnd=0.,track=0.,hw=0.):
    """coverage (8x) of `text`: cap height `cap` px, width factor sx, stems grown by `weight` px a side, corners rounded with radius `rnd` px; `hw` px a side of extra stem width against the thinning of narrow letters. Returns mask, x of ink start, baseline row (8x)."""
    f0=ImageFont.truetype(font,1000); H=f0.getbbox('H',anchor='ls'); size=cap*Z*1000/-H[1]; f=ImageFont.truetype(font,int(round(size))); pad=6*Z; x=pad; asc=int(cap*Z*1.25)+pad; P=[]
    for i,c in enumerate(text):
        adv=f.getlength(text[i:i+2])-f.getlength(text[i+1:i+2]) if i+1<len(text) else f.getlength(c); P.append((c,x)); x+=adv*sx+track*Z
    W=int(x+pad); M=np.full((int(cap*Z*1.6)+2*pad,W),-1e3,np.float32)
    for c,px in P:
        w=int(f.getlength(c)*1.3+4*pad); im=Image.new('L',(w,M.shape[0])); ImageDraw.Draw(im).text((2*pad,asc),c,font=f,fill=255,anchor='ls'); a=np.asarray(im).astype(np.float32)/255
        A=np.float32([[sx,0,px-2*pad*sx],[0,1,0]]); a=cv2.warpAffine(a,A,(W,M.shape[0]),flags=cv2.INTER_AREA if sx<1 else cv2.INTER_LINEAR)
        if hw: a=cv2.dilate(a,np.ones((1,2*int(round(hw*Z))+1),np.uint8))
        d=sdf(a)
        if weight: d=sdf(d+weight*Z>0)
        if rnd: d=sdf(sdf(d-rnd*Z>0)+rnd*Z>0)          # opening = round corners and stem ends
        M=np.maximum(M,d)
    return M,pad,asc
def cover(d,grow=0.): return np.clip(d+grow*Z+.5,0,1)
def down(a): h,w=(a.shape[0]//Z)*Z,(a.shape[1]//Z)*Z; return a[:h,:w].reshape(h//Z,Z,w//Z,Z,*a.shape[2:]).mean((1,3))
def shift(a,dx,dy,shape,fill=-1e3): return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(shape[1],shape[0]),flags=cv2.INTER_LINEAR,borderValue=fill)
def flat_label(font,text,box,cap,base,sx,fill,line,ring,weight=.6,rnd=1.,track=0.,align='l',size=None,hw=0.):
    """RGBA float picture (size = w,h) of one label: ink kept inside box (x0,x1), baseline row `base`. fill = RGB or function(row)->RGB; line = outline RGB; ring = outline width px."""
    d,pad,asc=word(font,text,cap,sx,weight,rnd,track,hw); xs=np.where((d>0).any(0))[0]; a0,a1=xs.min(),xs.max()+1; w=(a1-a0)/Z
    x={'l':box[0],'r':box[1]-w,'c':(box[0]+box[1]-w)/2}[align]; W,H=size; D=shift(d,x*Z-a0,base*Z-asc,(H*Z,W*Z)); F=cover(D); O=cover(D,ring)
    f=down(F); o=down(O); rows=np.array([fill(y) if callable(fill) else fill for y in range(H)],np.float32)[:,None,:]; t=np.divide(f,o,out=np.zeros_like(f),where=o>1e-3)[...,None]
    rgb=np.array(line,np.float32)*(1-t)+rows*t; return np.dstack([rgb,o*255]),(x,x+w)
