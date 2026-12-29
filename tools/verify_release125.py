# SPDX-License-Identifier: GPL-3.0-or-later
"""v1.25 check (as verify_release124.py, plus the pictures of gfx_update.pkl and the launcher archive): every archive entry of the new release data decodes to the text/font build (text_entries.pkl, font_entries.pkl,
Dub: dub_subtitle_entries.pkl) where that build differs from the original, and otherwise to exactly the entry of the previous release.
  DQH_VARIANT=Undub|Dub python verify_release125.py OLD_DATA NEW_DATA"""
import sys,os,glob,struct,json,hashlib,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import *
import ld
old,new=sys.argv[1:3]; mo,mn=[json.load(open(d+'/manifest.json')) for d in(old,new)]
rd=lambda d,n: b''.join(open(p,'rb').read() for p in sorted(glob.glob(f'{d}/{n}.add.[0-9][0-9][0-9]')))
ix=lambda p: list(struct.iter_unpack('<QQQQ',open(p,'rb').read()))
C=pickle.load(open(CACHE,'rb'))
T=dict(pickle.load(open(f'{BUILD}/text_entries.pkl','rb'))); F=pickle.load(open(f'{BUILD}/font_entries.pkl','rb')); T.update({k:v for k,v in F.items() if k[0]!='/'})
if VARIANT=='Dub': T.update(pickle.load(open(f'{BUILD}/dub_subtitle_entries.pkl','rb')))
G=pickle.load(open(f'{BUILD}/gfx_update.pkl','rb')); T.update(G)
assert mn['variant']==VARIANT==mo['variant'] and mn['version']==VERSION
for nm in('dqh1','dqh2','root'):
    pre='/' if nm=='root' else f'/{nm}/'
    b=mn[nm]['orig_bin_size']; bo=rd(old,nm); bn=rd(new,nm); assert hashlib.sha256(bn).hexdigest()==mn[nm]['add_sha256'] and b+len(bn)==mn[nm]['new_bin_size']<1<<32
    IO=ix(f'{old}/{nm}.idx'); IN=ix(f'{new}/{nm}.idx'); O=C[pre]['idx']; assert len(IO)==len(IN)==len(O)
    def get(e,bl):
        o,s,c,f=e
        if o<b: assert tuple(e)==tuple(O[i]); return None
        z=bl[o-b:o-b+c]; assert (o%0x200==0 or c==0) and len(z)==c,(hex(o),c,len(z),hex(b)); d=(ld.kt_decompress(z) if f else z[:s]) if c else b""; assert len(d)==s; return bytes(d)
    k=dict(text=0,old=0,orig=0)
    for i in range(len(IN)):
        n=get(IN[i],bn)
        if (pre,i) in T and bytes(T[(pre,i)])!=bytes(C[pre][i]): assert n==bytes(T[(pre,i)]),(nm,i); k['text']+=1; continue
        o=get(IO[i],bo)
        if o is None: assert n is None,(nm,i); k['orig']+=1
        else: assert n==o,(nm,i); k['old']+=1
    print(VARIANT,nm,'entries',len(IN),k)
def tree(d): return {os.path.relpath(p,d):hashlib.sha256(open(p,'rb').read()).hexdigest() for s in('loose','dub') for p in glob.glob(f'{d}/{s}/**/*',recursive=True) if os.path.isfile(p)}
a,c=tree(old),tree(new); assert a==c; print('loose/dub files identical to the previous release:',len(a)); print({k:mn[k] for k in('version','variant','date')})
