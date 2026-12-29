# SPDX-License-Identifier: GPL-3.0-or-later
"""The last Japanese labels of the interface sheets -> English pictures for gfx_update.py.
  python make.py SOURCE_FOLDER OUTPUT_FOLDER
SOURCE_FOLDER holds the current textures as PNG with the same names (NSW_dqh2_e8769_tex0.png ...). Only the pixels of the labels change."""
import os,sys,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image; from lettering import *
FN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','inter-latin-500-normal.ttf')
def u8(a): return np.clip(np.round(a),0,255).astype(np.uint8)
def put(a,lab,box):
    x0,y0,x1,y1=box; new=u8(lab); assert new.shape[:2]==(y1-y0,x1-x0); r=a[y0:y1,x0:x1]; r[new[...,3]>0]=new[new[...,3]>0]
def clear(a,box): a[box[1]:box[3],box[0]:box[2]]=0
def healstones(a):            # DQH2 battle sheet: 回復石. Style and colours of the PS4 labels "Monster Minions" and "Chat" beside it
    b=(442,90,540,126); clear(a,b)
    lab,s=flat_label(FN,'Healstones',(4.2,95.),21,28,.578,(112,176,184),(19,28,33),2.1,weight=.40,rnd=1.2,track=.35,align='c',size=(98,36),hw=.35); put(a,lab,b); return s
def random_(a):               # DQH1 quest sheet: ランダム. Its own colours: vertical gradient and 3 px outline
    b=(908,0,1012,36); clear(a,b); g=lambda y:tuple(np.interp(y,[8,25],c) for c in((196,82),(224,163),(250,238)))
    lab,s=flat_label(FN,'Random',(16.,88.),19.2,25.9,.70,g,(9,17,27),3.0,weight=.42,rnd=1.4,track=.15,align='c',size=(104,36),hw=.3); put(a,lab,b); return s
def template(a):
    orig=a.copy()             # DQH1 tutorial pictures: empty skill template, とくぎじゅもんの名前 x4
    for x0,y0 in((343,226),(44,352),(642,352),(343,473)):
        X0,X1,Y0,Y1=x0-8,x0+286,y0-2,y0+32; r=a[Y0:Y1,X0:X1].astype(np.float32); rgb=r[...,:3]; m=((rgb[...,2]>112)&(rgb[...,0]-rgb[...,2]>52)&(rgb[...,0]>172)).astype(np.uint8); m=cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32); m[:,:4]=0; m[:,-4:]=0
        w=1-m; wk=w.copy(); wk[:,:x0+13-X0]=0; f=lambda q:cv2.GaussianBlur(q,(0,0),14,sigmaY=.6); den=f(wk); near=np.dstack([f(rgb[...,i]*wk) for i in range(3)])/np.maximum(den,1e-4)[...,None]      # rows of the box shadow: the same rows beside the letters
        py,px=(y0+31,X0) if y0<460 else (386,X0-291); q=orig[py:py+Y1-Y0,px:px+X1-X0,:3].astype(np.float32); sh=4 if y0>460 else 5; u=w[sh:]>.5; q+=(rgb[sh:][u].mean(0)-q[sh:][u].mean(0))      # below it: a clean piece of the same parchment
        k=np.repeat(np.clip((np.arange(m.shape[0])-sh+.5),0,1)[:,None,None],m.shape[1],1); k[:,:x0+13-X0]=1; bg=np.where(den[...,None]>.15,near,q)*(1-k)+q*k; grain=0
        t=m[...,None]; t=cv2.GaussianBlur(t[...,0],(3,3),0)[...,None]; new=rgb*(1-t)+(bg+grain)*t
        d,pad,asc=word(FN,'Spell/Ability Name',21.5,.99,.8,.8,.2,.0); xs=np.where((d>0).any(0))[0]; wd=(xs.max()+1-xs.min())/Z; H,W=new.shape[:2]; cx=x0+138-X0; D=shift(d,(cx-wd/2)*Z-xs.min(),(y0+25.6-Y0)*Z-asc,(H*Z,W*Z)); c=down(cover(D))[...,None]
        a[Y0:Y1,X0:X1,:3]=u8(new*(1-c)+np.array([253,226,148],np.float32)*c)
    return wd
def counter1(a): clear(a,(660,5,692,37)); return 'DQH1 匹 (counter for animals, no English word)'
def counter2(a): clear(a,(336,281,360,312)); return 'DQH2 匹'
JOBS=[('dqh2_e8769_tex0',healstones),('dqh1_e5555_tex1',random_),('dqh1_e12_tex0',counter1),('dqh2_e54_tex0',counter2),('root_e1_tex0',counter2)]+[('dqh1_e5571_sub%d'%k,template) for k in(263,265,267,269)]
if __name__=='__main__':
    src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
    for n,f in JOBS:
        a=np.array(Image.open(f'{src}/NSW_{n}.png').convert('RGBA')); o=a.copy(); r=f(a); ys,xs=np.where((a!=o).any(2)); Image.fromarray(a,'RGBA').save(f'{out}/NSW_{n}.png'); print(n,r,'changed',(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())))
