# SPDX-License-Identifier: GPL-3.0-or-later
"""Text add-on for an installed v1.22 mod (test patches): only the changed text entries, added at the end of LINKDATA.BIN.
make_text_test.py OUT_FOLDER   (needs build/text_entries.pkl and dub_subtitle_entries.pkl from assemble_text.py, and data/, data_dub/ of v1.22)
Writes OUT/<game>_<edition>.idx_old/.idx_new and one .add file per game and edition, and info.json for the installer."""
import os,sys,glob,struct,hashlib,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import *
from kt import kt_compress
import ld
h=lambda b: hashlib.sha256(b).hexdigest()
def main(out):
    os.makedirs(out,exist_ok=True); C=pickle.load(open(CACHE,'rb')); T=pickle.load(open(f'{BUILD}/text_entries.pkl','rb')); D=pickle.load(open(f'{BUILD}/dub_subtitle_entries.pkl','rb')); info={}
    for ed,dd in (('Undub','data'),('Dub','data_dub')):
        man=json.load(open(f'{REPO}/{dd}/manifest.json')); parts={**T,**(D if ed=='Dub' else {})}; assert man['version']=='1.22' and man['variant']==ed,(man['version'],man['variant'])
        for nm in ('dqh1','dqh2'):
            pre=f'/{nm}/'; old=open(f'{REPO}/{dd}/{nm}.idx','rb').read(); base=man[nm]['new_bin_size']; o0=man[nm]['orig_bin_size']
            add0=b''.join(open(p,'rb').read() for p in sorted(glob.glob(f'{REPO}/{dd}/{nm}.add.[0-9][0-9][0-9]'))); assert o0+len(add0)==base and h(old)==man[nm]['new_idx_sha256']
            E=[list(x) for x in struct.iter_unpack('<QQQQ',old)]; blob=bytearray(); ch=[]
            for (p,e),raw in sorted(parts.items()):
                if p!=pre: continue
                off,size,cs,comp=E[e]
                if off>=o0: cur=add0[off-o0:off-o0+cs]; cur=ld.kt_decompress(cur) if comp else cur[:size]
                else: cur=C[pre][e]                                   # not changed in v1.22
                if bytes(cur)==bytes(raw): continue
                stored=C[pre]['idx'][e][3]==0; z=raw if stored else kt_compress(raw)
                while (base+len(blob))%0x200: blob+=b'\0'
                E[e]=[base+len(blob),len(raw),len(z),0 if stored else 1]; blob+=z; ch.append(e)
                back=bytes(z) if stored else ld.kt_decompress(bytes(z)); assert back==bytes(raw),(nm,e)
            while (base+len(blob))%0x200: blob+=b'\0'
            new=b''.join(struct.pack('<QQQQ',*x) for x in E); f=f'{nm}_{ed}'
            for n,b in ((f+'.idx_old',old),(f+'.idx_new',new),(f+'.add',bytes(blob))): open(os.path.join(out,n),'wb').write(b)
            info[f]=dict(game=nm,edition=ed,base=base,add=len(blob),idx_old=h(old),idx_new=h(new),blob=h(blob),entries=ch); print(f,'entries',len(ch),ch,'bytes',len(blob))
    json.dump(info,open(os.path.join(out,'info.json'),'w'),indent=1)
if __name__=='__main__': main(sys.argv[1])
