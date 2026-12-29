# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,numpy as np; import g1t, bc
from PIL import Image
C=pickle.load(open(CACHE,'rb'))
def inject(pre,e,strip_png,y0,cell_w,d=None):
    d=bytearray(d or C[pre][e]); im,ti=g1t.decode(bytes(d),0); assert ti['type']==0x5b and ti['mips']<=1, ti
    a=np.array(im); w,h=im.size
    s=np.asarray(Image.open(strip_png)); sh,sw=s.shape[:2]
    assert not a[y0:y0+sh,0:sw,3].any() or y0>=2012,'font cells in use'
    a[y0:y0+sh,0:sw]=s
    p=ti['data']; size=(w//4)*(h//4)*16
    blob=bytearray(d[p:p+size]); bc.encode_band(a,0,y0,sw,y0+sh,blob,w)
    d[p:p+size]=blob
    chk,_=g1t.decode(bytes(d),0); chk.crop((0,y0-40,min(w,2400),h)).save(os.path.join(BUILD,'atlas_check_'+pre.strip('/')+'.png'))
    return bytes(d)
B=lambda n: os.path.join(BUILD,n)
# accented letters: DQH1 in the empty row 62 (20 px cells), DQH2 in the empty row 33 (36 px cells)
out={('/dqh1/',13):inject('/dqh1/',13,B('ext_dqh1.png'),1984,20,inject('/dqh1/',13,B('ascii_dqh1.png'),2016,20)),
     ('/dqh2/',55):inject('/dqh2/',55,B('ext_dqh2.png'),33*36,36,inject('/dqh2/',55,B('ascii_dqh2_full.png'),2012,24)),
    }
if '/' in C: out[('/',2)]=inject('/',2,os.path.join(BUILD,'ascii_dqh2.png'),2012,24)   # launcher (not in a cache made for the two games only)
pickle.dump(out,open(os.path.join(BUILD,'font_entries.pkl'),'wb'))
print('ok')
