# SPDX-License-Identifier: GPL-3.0-or-later
"""Textures that changed after the last full graphics build -> BUILD/gfx_update.pkl, used by assemble_from_release.py (which otherwise takes all graphics over from the previous release).
  python gfx_update.py OLD_DATA_FOLDER PICTURE_FOLDER [PICTURE_FOLDER ...]
Pictures: NSW_dqh1_e5621_tex0.png (texture 0 of an entry), NSW_root_e1_tex0.png (launcher archive), NSW_dqh2_e8785_sub134.png (texture 0 of a sub-entry of a container, plain or compressed).
Entries that the old release does not contain yet are taken from the entry cache (extract_entries.py)."""
import os,sys,re,glob,pickle,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import *
import ld,g1t,json,bcbest; from PIL import Image; from kt import kt_compress
KEPT=[]
PRE={'dqh1':'/dqh1/','dqh2':'/dqh2/','root':'/'}
def reader(old,nm):
    I=ld.idx(f'{old}/{nm}.idx'); base=json.load(open(old+'/manifest.json'))[nm]['orig_bin_size']; blob=b''.join(open(p,'rb').read() for p in sorted(glob.glob(f'{old}/{nm}.add.[0-9][0-9][0-9]')))
    def ent(e):
        o,s,c,z=I[e]
        if o<base: d=pickle.load(open(CACHE,'rb'))[PRE[nm]].get(e); assert d is not None,(nm,e,'neither in the release nor in the entry cache'); print('from the entry cache:',nm,e); return bytes(d)
        b=blob[o-base:o-base+(c if z else s)]; return ld.kt_decompress(b) if z else b
    return ent
def put(g,f,i=0,orig=None):
    g=bytearray(g); t=g1t.tex_info(bytes(g),i); a=np.array(Image.open(f).convert('RGBA')); w,h=t['w'],t['h']; assert a.shape[:2]==(h,w) and t['type'] in(1,0x59,0x5b),(f,t); o=t['data']
    if t['type']==1: g[o:o+w*h*4]=a.tobytes(); return bytes(g)          # uncompressed: the picture has the byte order of the file (blue first)
    n=w*h*(8 if t['type']==0x59 else 16)//16; src=None
    if orig is not None: q=g1t.tex_info(orig,i); assert (q['w'],q['h'],q['type'])==(w,h,t['type']),(f,q); src=orig[q['data']:q['data']+n]
    b,keep,worst=bcbest.encode(a,t['type'],src); KEPT.append((os.path.basename(f),round(keep,3),round(worst,1))); g[o:o+n]=b; return bytes(g)
def parts(d): c=struct.unpack_from('<I',d)[0]; p=struct.unpack_from(f'<{2*c}I',d,4); pair=p[0]+p[1]<=p[2]; return pair,[(p[2*k],p[2*k+1]) if pair else (p[k],p[c+k]) for k in range(c)]
def put_sub(d,f,i,orig=None):
    pair,S=parts(d); o,s=S[i]; sub=d[o:o+s]; os_=None
    if orig is not None: x,y=parts(orig)[1][i]; os_=orig[x:x+y]; os_=os_ if os_[:4]==b'GT1G' else ld.kt_decompress(os_)
    if sub[:4]==b'GT1G': x=put(sub,f,0,os_); assert len(x)==s; return d[:o]+x+d[o+s:]
    assert pair,(f,'compressed sub-entries: only the (offset,size) layout'); subs=[d[a:a+b] for a,b in S]; subs[i]=kt_compress(put(ld.kt_decompress(sub),f,0,os_),chunk=struct.unpack_from('<I',sub)[0])     # as cont_build in gfxbuild.py
    out=bytearray(struct.pack('<I',len(S))); q=4+8*len(S)
    for z in subs: out+=struct.pack('<II',q,len(z)); q+=len(z)
    return bytes(out)+b''.join(subs)
def main(old,*folders):
    out={}; C=pickle.load(open(CACHE,'rb')); R={nm:reader(old,nm) for nm in PRE}; n=0
    for folder in folders:
        for f in sorted(glob.glob(folder+'/NSW_*.png')):
            m=re.fullmatch(r'NSW_(dqh1|dqh2|root)_e(\d+)_(?:tex(\d+)|sub(\d+))\.png',os.path.basename(f)); assert m,f; nm,e=m[1],int(m[2]); k=(PRE[nm],e); d=out.get(k) or R[nm](e)
            og=C.get(PRE[nm],{}).get(e); og=bytes(og) if og is not None else None; out[k]=put(d,f,int(m[3]),og) if m[3] else put_sub(d,f,int(m[4]),og); n+=1
    pickle.dump(out,open(f'{BUILD}/gfx_update.pkl','wb')); json.dump(KEPT,open(f'{BUILD}/gfx_update_quality.json','w')); print('pictures',n,'entries',len(out),'compressed',len(KEPT),'worst block error',max([k[2] for k in KEPT],default=0))
if __name__=='__main__': main(*sys.argv[1:])
