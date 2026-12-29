# SPDX-License-Identifier: GPL-3.0-or-later
"""Compares new release data with (previous release + test patch) entry by entry: python verify_release.py OLD_DATA NEW_DATA TEST_FILES EDITION"""
import sys,os,glob,struct,json,hashlib,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import *
import ld
old,new,tf,ed=sys.argv[1:5]; mo,mn=[json.load(open(d+'/manifest.json')) for d in(old,new)]
rd=lambda d,n: b''.join(open(p,'rb').read() for p in sorted(glob.glob(f'{d}/{n}.add.[0-9][0-9][0-9]')))
ix=lambda p: list(struct.iter_unpack('<QQQQ',open(p,'rb').read()))
C=pickle.load(open(CACHE,'rb'))
for nm in('dqh1','dqh2','root'):
    b=mn[nm]['orig_bin_size']; bo=rd(old,nm); bn=rd(new,nm)
    if nm=='root': assert bo==bn and ix(f'{old}/root.idx')==ix(f'{new}/root.idx'); print('root identical'); continue
    I=ix(f'{tf}/{nm}_{ed}.idx_new'); T=open(f'{tf}/{nm}_{ed}.add','rb').read(); bt=bo+T; N=ix(f'{new}/{nm}.idx'); O=C[f'/{nm}/']['idx']; assert len(I)==len(N)
    assert hashlib.sha256(bn).hexdigest()==mn[nm]['add_sha256'] and b+len(bn)==mn[nm]['new_bin_size']<1<<32
    def get(e,bl):
        o,s,c,f=e; z=bl[o-b:o-b+c]; assert o>=b and len(z)==c and o%0x200==0; d=ld.kt_decompress(z) if f else z[:s]; assert len(d)==s; return bytes(d)
    ch=same=0; end=0
    for i,(x,y) in enumerate(zip(I,N)):
        if tuple(x)==tuple(y)==tuple(O[i]): same+=1; continue   # original entry (the last one is an empty placeholder)
        if y[0]<b: assert tuple(x)==tuple(y)==tuple(O[i]) or (get(x,bt)==bytes(C[f'/{nm}/'].get(i,b'?'))),(nm,i); same+=1; continue
        assert x[0]>=b and x[3]==y[3] and get(x,bt)==get(y,bn),(nm,i); assert y[0]>=end; end=y[0]+y[2]; ch+=1
    print(nm,'entries',len(N),'original',same,'patched, equal to',tf.split('/')[-2],':',ch)
def tree(d): return {os.path.relpath(p,d):hashlib.sha256(open(p,'rb').read()).hexdigest() for s in('loose','dub') for p in glob.glob(f'{d}/{s}/**/*',recursive=True) if os.path.isfile(p)}
a,c=tree(old),tree(new); assert a==c; print('movie files identical',len(a)); print({k:mn[k] for k in('version','variant','date')})
