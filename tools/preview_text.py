# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import numpy as np, json, sys
from PIL import Image
from fontpatch import FALLBACK2
W=json.load(open(os.path.join(BUILD,'ascii_widths.json')))
def enc(s):
    for k,v in FALLBACK2.items(): s=s.replace(k,v)
    return s
def render(s,game,size=48):
    strip=Image.open(f'{BUILD}/ascii_{game}.png'); cw,ch,em=(20,32,32) if game=='dqh1' else (24,36,36)
    w=W[game]; sc=size/em
    s=enc(s); x=4.0
    out=Image.new('RGBA',(int(size*0.8*len(s))+40,int(size*1.3)),(30,30,70,255))
    for c in s:
        i=ord(c)-0x20
        qw=size if game=='dqh1' else int(size*31/36)
        cell=strip.crop((i*cw,0,(i+1)*cw,ch)).resize((qw,int(ch*sc)),Image.BILINEAR)   # quad = full em wide
        out.alpha_composite(cell,(int(x),4))
        x+= (10 if c==' ' and game=='dqh1' else 12*36/36 if c==' ' else w[i])*sc
    return out.crop((0,0,int(x)+8,out.height))
lines=["Luceus, Aurora and Healix set off for Accordia's castle.","‘Venture Forth with this Party’ – Überkilling Machine, Marquis de Léon","0123456789 Gold: 1,250  Victory's Secret (MP +15%)"]
ims=[render(l,g) for g in ('dqh1','dqh2') for l in lines]
H=sum(i.height for i in ims); Wd=max(i.width for i in ims); o=Image.new('RGB',(Wd,H)); y=0
for i in ims: o.paste(i.convert('RGB'),(0,y)); y+=i.height
o.save(os.path.join(BUILD,'preview_text.png')); print(o.size)
