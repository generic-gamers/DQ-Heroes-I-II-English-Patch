# SPDX-License-Identifier: GPL-3.0-or-later
"""Final pictures of the interface sheets (29 Dec 2026). Official PS4 English art is used as it is; nothing here is lettered except 'Attack 4', which the PS4 English version left in Japanese.
  python sheets.py CURRENT ORIGINAL PS4 OUTPUT
CURRENT = the pictures the sheets were built from until v1.24, ORIGINAL = the Japanese Switch textures, both as NSW_<archive>_e<entry>_tex<n>.png; PS4 = the PS4 English textures. Pictures of uncompressed textures keep the byte order of the file (blue first)."""
import sys,os,numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
CUR,ORG,PS4,OUT=sys.argv[1:5]; os.makedirs(OUT,exist_ok=True)
cur=lambda n:np.array(Image.open(f'{CUR}/NSW_{n}.png').convert('RGBA')); org=lambda n:np.array(Image.open(f'{ORG}/NSW_{n}.png').convert('RGBA')); ps4=lambda n:np.array(Image.open(f'{PS4}/{n}.png').convert('RGBA'))
def save(n,a): Image.fromarray(a,'RGBA').save(f'{OUT}/NSW_{n}.png'); print(n)
def rect(dst,r,src,s=None): x,y,w,h=r; sx,sy=s or (x,y); dst[y:y+h,x:x+w]=src[sy:sy+h,sx:sx+w]
swap=lambda a:a[...,[2,1,0,3]]
def logos():
    for n in('root_e5_tex0','dqh1_e82_tex0','dqh2_e898_tex0'): save(n,swap(cur(n)))                         # KOEI TECMO: red and blue were exchanged
def coop():
    for i in range(6): save(f'dqh2_e8765_tex{i}',org(f'dqh2_e8765_tex{i}'))                                   # no text on them; the PS4 pictures had PlayStation buttons and exchanged colours
def loading():
    a=cur('dqh2_e54_tex3')
    for x,y,w,h in((744,132,180,60),(864,276,120,36),(864,312,120,36)): a[y:y+h,x:x+w]=swap(a[y:y+h,x:x+w])      # Loading, Connecting..., Saving...
    save('dqh2_e54_tex3',a); save('root_e1_tex3',a)
def quests():                                                                                                # DQH1 5554: the PS4 sheet has no icons 28-37 and the envelope icons are elsewhere
    a,c=org('dqh1_e5554_tex0'),cur('dqh1_e5554_tex0')
    for r in((432,336,168,72),(0,592,384,96),(0,688,384,96),(840,408,96,60),(904,468,96,60),(904,528,96,60)): rect(a,r,c)
    save('dqh1_e5554_tex0',a)
def battle1():
    a,o,p=cur('dqh1_e5560_tex2'),org('dqh1_e5560_tex2'),ps4('PS4EN_dqh1_e_4982_tex2')
    rect(a,(0,560,192,192),o); rect(a,(192,560,384,96),p,(384,560)); rect(a,(0,0,1320,184),p); rect(a,(0,184,1320,184),p); save('dqh1_e5560_tex2',a)
    a=cur('dqh1_e12_tex5'); p=ps4('PS4EN_dqh1_e_42_tex5'); rect(a,(0,0,268,96),p); save('dqh1_e12_tex5',a)
def skills():
    a=cur('dqh2_e8764_tex5'); rect(a,(540,516,336,60),ps4('PS4EN_dqh2_e_4104_tex5'),(0,456)); save('dqh2_e8764_tex5',a)   # the PS4 label of this place: Spells and Abilities
def attack4():
    # DQH1 button guide, 攻撃４: still Japanese on the PS4 English sheet. "Attack" = the letters of the official label "Attack 1" (PS4 battle sheet, same typeface), only the 4 is drawn; colours, outline and glow as in "Menu" below it
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cv2; from lettering import word,sdf,cover,down,shift,Z
    p=ps4('PS4EN_dqh1_e_4982_tex2').astype(np.float32)[768:806,984:1077]; m=np.clip((p[...,:3].mean(-1)-60)/85,0,1)*(p[...,3]>240); m=np.pad(m,4); k=.98; M=cv2.resize(m,None,fx=Z*k,fy=Z*k,interpolation=cv2.INTER_CUBIC); M=cv2.GaussianBlur(M,(0,0),Z*.32); d=sdf(M)
    ys=np.where((d>0).any(1))[0]; xs=np.where((d>0).any(0))[0]; f,_,asc=word(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','texgyretermes-bold.otf'),'4',(ys.max()+1-ys.min())/Z,1.12,.05); fx=np.where((f>0).any(0))[0]
    a=cur('dqh1_e5572_tex0'); X0,Y0,W,H=684,0,330,86; old=a[Y0:Y0+H,X0:X0+W].astype(np.float32); a[Y0:Y0+H,X0:X0+W]=0; dx=12; new=np.zeros_like(old); B=old[:,:170].copy(); B[:,154:]=0
    for x in range(834,848): B[:,x-X0]=old[:,1538-x-X0] if 1538-x-X0>=0 else 0           # the glow was cut off beside the X button: mirrored from the left side of the first button
    new[:,dx:dx+170]=B; base=59.2; tx=844.5+dx-X0; w=(xs.max()+1-xs.min())/Z; D=np.maximum(shift(d,tx*Z-xs.min(),base*Z-ys.max()-1,(H*Z,W*Z)),shift(f,(tx+w+11)*Z-fx.min(),base*Z-asc,(H*Z,W*Z)))
    F,O,G=down(cover(D)),down(cover(D,2.3)),down(cover(D,6.2)); G=cv2.GaussianBlur(G,(0,0),2.6)*204; top=base-(ys.max()+1-ys.min())/Z; row=np.array([[np.interp((y-top)/(base-top),[0,.58,1],c) for c in((174,221,176),(232,242,225),(243,245,235))] for y in range(H)],np.float32)[:,None]
    t=np.divide(F,O,out=np.zeros_like(F),where=O>1e-3)[...,None]; ink=np.array([0,20,50],np.float32)*(1-t)+row*t; glow=np.maximum(G,new[...,3]); base_rgb=np.where((new[...,3]>=G)[...,None],new[...,:3],np.array([231,240,240],np.float32)); al=O*255+glow*(1-O); rgb=(ink*(O*255)[...,None]+base_rgb*(glow*(1-O))[...,None])/np.maximum(al,1e-3)[...,None]
    r=np.dstack([rgb,al]); r[al<.5]=0; a[Y0:Y0+H,X0:X0+W]=np.clip(np.round(r),0,255); xs=np.where((al>8).any(0))[0]; print('attack 4: columns',xs.min()+X0,xs.max()+X0); save('dqh1_e5572_tex0',a)
if __name__=='__main__': attack4(); logos(); coop(); loading(); quests(); battle1(); skills()
