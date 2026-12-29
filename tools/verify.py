# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,struct,json,re,collections,glob,numpy as np
import ld, g1t
from xl import parse, find_all
C=pickle.load(open(CACHE,'rb'))
parts={}
for name in ['text_entries','font_entries','gfx_entries']: parts.update(pickle.load(open(f'{BUILD}/{name}.pkl','rb')))
if VARIANT=='Dub':   # the same English voice and wave banks assemble_patch.py adds
    parts[('/dqh1/',6071)]=open(os.path.join(DUB_WORK,'dqh1_e6071_en.bin'),'rb').read()
    parts[('/dqh2/',186)]=open(os.path.join(DUB_WORK,'dqh2_e186_en.bin'),'rb').read()
    for f in sorted(glob.glob(os.path.join(DUB_WORK,'wavebanks','dqh[12]_e*.bin'))):
        b=os.path.basename(f); parts[('/'+b[:4]+'/',int(b[6:11]))]=open(f,'rb').read()
man=json.load(open(os.path.join(DATA_DIR,'manifest.json')))
NAME={'/dqh1/':'dqh1','/dqh2/':'dqh2','/':'root'}
ok=bad=0
for pre,nm in NAME.items():
    new=ld.idx(f'{DATA_DIR}/{nm}.idx'); old=C[pre]['idx']; add=b''.join(open(p,'rb').read() for p in sorted(glob.glob(f'{DATA_DIR}/{nm}.add.[0-9][0-9][0-9]')))
    base=man[nm]['orig_bin_size']
    assert len(new)==len(old)
    for i,(a,b) in enumerate(zip(old,new)):
        if a==b: continue
        off,size,cs,comp=b
        assert off>=base and off+cs<=base+len(add) and off%0x200==0, (nm,i)
        d=ld.kt_decompress(add[off-base:off-base+cs]) if comp else add[off-base:off-base+size]
        if len(d)!=size or d!=parts[(pre,i)]: bad+=1; print('MISMATCH',nm,i)
        else: ok+=1
    changed=sum(1 for a,b in zip(old,new) if a!=b)
    print(nm,'changed index entries',changed,'expected',sum(1 for k in parts if k[0]==pre))
print('entries verified',ok,'bad',bad)
