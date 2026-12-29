# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,json,numpy as np; import g1t
from gfxtargets import find_g1t
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
C=pickle.load(open(CACHE,'rb'))
off,g,p=find_g1t(C['/dqh1/'][5572],[]); sw,ti=g1t.decode(g,0)
EN=Image.open(os.path.join(GFX_DIR,'D1-03_Controller button guide/NSW_dqh1_e5572_tex0.png')).convert('RGBA')
BOXES=json.load(open(os.path.join(TOOLS,'guide_d1_boxes.json')))  # (x,y,w,h) label boxes: PS4 English sheet / Switch sheet
eb=[tuple(b) for b in BOXES['d1en_boxes']]
# split block 10 (L Defend | A Coup de Grace) at its widest internal column gap
x,y,w,h=eb[10]; a=np.asarray(EN)[y:y+h,x:x+w,3]>20; cols=a.any(0)
runs=[];s=None
for i,c in enumerate(cols):
    if not c and s is None: s=i
    if c and s is not None: runs.append((i-s,s,i)); s=None
_,g0,g1=max(r for r in runs if r[1]>0); defend=(x,y,g0,h); coup=(x+g1,y,w-g1,h)
def crop(b):
    x,y,w,h=b; im=EN.crop((x,y,x+w,y+h)); bb=im.getbbox(); return im.crop(bb)
# 'YYX 攻撃4' block: keep its buttons, replace the Japanese with English
yyx=crop(eb[6]); A=np.asarray(yyx)[:,:,3]>20; cols=A.any(0)
gaps=[];s=None
for i,c in enumerate(cols):
    if not c and s is None: s=i
    if c and s is not None: gaps.append((i-s,s,i)); s=None
# the Japanese text starts after the last wide gap following the X button
_,gs,ge=sorted(gaps,key=lambda t:t[1])[-1] if gaps else (0,yyx.width,yyx.width)
btns=yyx.crop((0,0,224,yyx.height))
def styled(text,h):
    f=ImageFont.truetype(os.path.join(FONTS_DIR,'philosopher-latin-700-normal.ttf'),int(h*0.62))
    W=int(f.getlength(text))+24; im=Image.new('RGBA',(W,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    glow=Image.new('RGBA',im.size,(0,0,0,0)); dg=ImageDraw.Draw(glow)
    dg.text((12,h*0.16),text,font=f,fill=(255,255,255,230),stroke_width=7,stroke_fill=(255,255,255,200)); glow=glow.filter(ImageFilter.GaussianBlur(4))
    im.alpha_composite(glow)
    d.text((12,h*0.16),text,font=f,fill=(205,238,255,255),stroke_width=3,stroke_fill=(16,40,96,255))
    return im.crop(im.getbbox())
att=styled('Attack 4',btns.height)
yyx_en=Image.new('RGBA',(btns.width+12+att.width,max(btns.height,att.height)),(0,0,0,0))
yyx_en.alpha_composite(btns,(0,(yyx_en.height-btns.height)//2)); yyx_en.alpha_composite(att,(btns.width+12,(yyx_en.height-att.height)//2))
LEFT=[crop(eb[2]),crop(eb[4]),crop(eb[0]),crop(eb[3]),crop(eb[1]),crop(eb[5])]
RIGHT=[yyx_en,crop(eb[8]),crop(eb[9]),crop(eb[7]),crop(defend),crop(coup)]
# Switch button diameter vs English button diameter -> natural scale
NAT=0.64
out=Image.new('RGBA',sw.size,(0,0,0,0)); LOG=[]
swb=[tuple(b) for b in BOXES['d1guide_boxes']]
def place(im,cell,center,label):
    cx0,cy0,cw,ch=cell
    s=min(NAT,(cw-10)/im.width,(ch-8)/im.height)
    r=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
    x=int(min(max(center[0]-r.width/2,cx0+4),cx0+cw-4-r.width)); y=int(cy0+(ch-r.height)/2)
    out.alpha_composite(r,(x,y)); LOG.append((label,round(s,3),round(s/NAT,3)))
for k,im in enumerate(LEFT):
    b=swb[k]; place(im,(0,128*k,656,128),(b[0]+b[2]/2,b[1]+b[3]/2),f'left{k}')
for k,im in enumerate(RIGHT):
    b=swb[6+k]; place(im,(656,96*k,368,96),(b[0]+b[2]/2,b[1]+b[3]/2),f'right{k}')
# keep everything of the Switch texture outside the guide cells (nothing else is there, but be safe)
out.save(os.path.join(BUILD,'D1-03_guide_switch_layout.png')); print(LOG)
bg=Image.new('RGBA',out.size,(60,60,90,255)); bg.alpha_composite(out); bg.convert('RGB').crop((0,0,1024,780)).save(os.path.join(BUILD,'D1-03_preview.png'))
