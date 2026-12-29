# SPDX-License-Identifier: GPL-3.0-or-later
"""New release data from the data of the previous release plus the text of assemble_text.py, for a version that changes only text (and the program file).
  DQH_VARIANT=Undub|Dub python assemble_from_release.py OLD_DATA_FOLDER NEW_DATA_FOLDER
The font entries of both games come from fontinject.py; graphics, voices and movies are taken over byte for byte; result: the same layout as assemble_patch.py writes."""
import os,sys,glob,struct,hashlib,json,shutil,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import *
from kt import kt_compress
import ld
h=lambda b: hashlib.sha256(b).hexdigest()
def main(old,new):
    assert not os.path.exists(new),'the new folder must not exist'
    man=json.load(open(old+'/manifest.json')); assert man['variant']==VARIANT; C=pickle.load(open(CACHE,'rb'))
    T=dict(pickle.load(open(f'{BUILD}/text_entries.pkl','rb')))
    F=pickle.load(open(f'{BUILD}/font_entries.pkl','rb')); T.update({k:v for k,v in F.items() if k[0]!='/'})     # since build 36 the program needs the font rows with the accented letters
    if VARIANT=='Dub': T.update(pickle.load(open(f'{BUILD}/dub_subtitle_entries.pkl','rb')))
    U=f'{BUILD}/gfx_update.pkl'; G=pickle.load(open(U,'rb')) if os.path.exists(U) else {}; assert not set(G)&set(T); T.update(G); print('updated graphics entries',len(G))     # gfx_update.py: pictures changed since the previous release
    os.makedirs(new)
    rt=any(p=='/' for p,_ in T); assert not rt or not any(p=='/' for p,_ in set(T)-set(G))      # launcher archive: only updated graphics
    for nm,pre in (('dqh1','/dqh1/'),('dqh2','/dqh2/'))+((('root','/'),) if rt else ()):
        m=man[nm]; base=m['orig_bin_size']; blob0=b''.join(open(p,'rb').read() for p in sorted(glob.glob(f'{old}/{nm}.add.[0-9][0-9][0-9]'))); assert h(blob0)==m['add_sha256']
        I0=open(f'{old}/{nm}.idx','rb').read(); assert h(I0)==m['new_idx_sha256']; O=[list(e) for e in C[pre]['idx']]; assert h(b''.join(struct.pack('<QQQQ',*e) for e in O))==m['orig_idx_sha256']
        P=[list(e) for e in struct.iter_unpack('<QQQQ',I0)]; E=[list(e) for e in O]; blob=bytearray(); n=t=0
        for i in range(len(E)):
            if (pre,i) in T:
                raw=bytes(T[(pre,i)])
                if i in C.get(pre,{}) and raw==bytes(C[pre][i]): continue
                st=O[i][3]==0; z=raw if st else kt_compress(raw); rec=[len(raw),len(z),0 if st else 1]; t+=1
            elif P[i]!=O[i]:
                o,s,c,f=P[i]; z=blob0[o-base:o-base+c]; assert o>=base and len(z)==c; rec=[s,c,f]
            else: continue
            while (base+len(blob))%0x200: blob+=b'\0'
            E[i]=[base+len(blob)]+rec; blob+=z; n+=1
        while (base+len(blob))%0x200: blob+=b'\0'
        idx=b''.join(struct.pack('<QQQQ',*e) for e in E); open(f'{new}/{nm}.idx','wb').write(idx)
        for k in range(0,len(blob),25_000_000): open(f'{new}/{nm}.add.%03d'%(k//25_000_000+1),'wb').write(blob[k:k+25_000_000])
        m.update(entries=n,append_size=len(blob),new_bin_size=base+len(blob),new_idx_sha256=h(idx),add_sha256=h(bytes(blob)))
        new_g=sorted(e for p,e in G if p==pre and e not in m['groups']['gfx']); m['groups']['gfx']=sorted(m['groups']['gfx']+new_g)
        if new_g: print('graphics entries new in this release:',nm,new_g)
        m['groups']['text']=sorted(e for p,e in T if p==pre and (p,e) not in F and (p,e) not in G)
        print(VARIANT,nm,'entries',n,'text',t,'append',len(blob),'before',len(blob0))
    for f in ([] if rt else glob.glob(old+'/root.*')): shutil.copyfile(f,os.path.join(new,os.path.basename(f)))
    for d in ('loose','dub'):
        if os.path.isdir(f'{old}/{d}'): shutil.copytree(f'{old}/{d}',f'{new}/{d}')
    man.update(version=VERSION,date=DATE); json.dump(man,open(new+'/manifest.json','w'),indent=1)
if __name__=='__main__': main(*sys.argv[1:3])
