# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,numpy as np; import g1t
from PIL import Image
from gfxtargets import find_g1t, targets
exec(open(os.path.join(TOOLS,'gfxbuild.py')).read().split('def encode')[0].split('from gfxtargets')[1].split('\n',1)[1])
G=pickle.load(open(os.path.join(BUILD,'gfx_entries.pkl'),'rb'))
res=[]
for pre,e,path,ti,f,folder in jobs:
    off,g,p=find_g1t(G[(pre,e)],path)
    dec=np.asarray(g1t.decode(g,ti)[0].convert('RGBA')).astype(float)
    src=np.asarray(Image.open(f).convert('RGBA')).astype(float)
    al=src[:,:,3:]/255
    ce=(np.abs(dec[:,:,:3]-src[:,:,:3])*al).sum()/max(al.sum(),1)/1
    ae=np.abs(dec[:,:,3]-src[:,:,3]).mean()
    res.append((round(ce,1),round(ae,1),pre,e,hex(g1t.tex_info(g,ti)['type'])))
res.sort(reverse=True); print(res[:6]); print('mean',np.mean([r[0] for r in res]))
