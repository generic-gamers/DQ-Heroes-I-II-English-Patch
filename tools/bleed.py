# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import numpy as np
def bleed(a):
    # push-pull fill: transparent pixels take colour of nearest visible pixels (keeps BC endpoints off black)
    al=(a[:,:,3]>4).astype(np.float32)
    if al.all() or not al.any(): return a
    rgb=a[:,:,:3].astype(np.float32)
    levels=[(rgb*al[...,None],al)]
    while min(levels[-1][1].shape)>1:
        c,w=levels[-1]; H,W=w.shape; H2,W2=(H+1)//2*2,(W+1)//2*2
        c=np.pad(c,((0,H2-H),(0,W2-W),(0,0))); w=np.pad(w,((0,H2-H),(0,W2-W)))
        c=c.reshape(H2//2,2,W2//2,2,3).sum((1,3)); w=w.reshape(H2//2,2,W2//2,2).sum((1,3))
        levels.append((c,w))
    fill=levels[-1][0]/np.maximum(levels[-1][1],1e-6)[...,None]
    for c,w in reversed(levels[:-1]):
        H,W=w.shape
        up=np.repeat(np.repeat(fill,2,0),2,1)[:H,:W]
        fill=np.where((w>0)[...,None],c/np.maximum(w,1e-6)[...,None],up)
    out=a.copy(); m=al==0
    out[m,:3]=fill[m].clip(0,255).astype(np.uint8)
    return out
