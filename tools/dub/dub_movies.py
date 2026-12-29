# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition, step 2: English audio for every story movie that has an English track on PS4.

  python dub_movies.py EXTRACT_FOLDER      (EXTRACT_FOLDER = output of dub_extract.py; writes DQH_DUB_WORK/movie/)

Movies left alone: the openings and the DQH2 prologue (the patch ships English-picture versions of them with the
Switch music; the PS4 files have one music track), LG30 (logo) and any movie whose PS4 file has a single audio
track or does not exist (EV41 is Switch-only)."""
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import DUB_WORK
import movie_audio as M, mp4audio as A
SKIP={'dqh1/movie/mv002.mp4','dqh2/movie/OPEN.mp4','dqh2/movie/PROLOGUE.mp4','dqh2/movie/LG30.mp4'}
def ps4_name(g,name):
    return f'ps4/dqh1/{name[:-4]}_scenario.mp4' if g=='dqh1' else f'ps4/dqh2/{name}'
def main(ext):
    idx=json.load(open(os.path.join(ext,'index.json'))); out=os.path.join(DUB_WORK,'movie'); os.makedirs(out,exist_ok=True)
    res_p=os.path.join(DUB_WORK,'movies.json'); res=json.load(open(res_p)) if os.path.exists(res_p) else {}
    for rel,m in sorted(idx.items()):
        if not rel.startswith('nsw/'): continue
        _,g,name=rel.split('/'); key=f'{g}/movie/{name}'
        if key in SKIP: continue
        p=ps4_name(g,name)
        if p not in idx: print('no PS4 movie:',key); continue
        sa=os.path.join(ext,m['aud']); pa=os.path.join(ext,idx[p]['aud'])
        if not (os.path.exists(sa) and os.path.exists(pa)): continue   # not copied here yet
        info,PT,_=M.read_aud(pa)
        if len(PT)<2: print('PS4 movie has one audio track:',key); continue
        if PT[0][1]==PT[1][1]: print('PS4 audio tracks identical:',key); continue
        fn=f'{g}__{name[:-4]}.dqha'
        if key in res and os.path.exists(os.path.join(out,fn)): continue
        pk,inf=M.build(sa,pa)
        A.write_packets(os.path.join(out,fn),pk)
        _,ST,_=M.read_aud(sa); old=sum(map(len,ST[0][1])); new=sum(map(len,pk))
        res[key]=dict(packets=fn,frames=len(pk),orig_size=m['size'],orig_sha256=m['sha256'],out_size=m['size']-old+new,
                      out_sha256=None,offset=inf['offset'],jp_corr=inf['corr'],matrix=inf['matrix'])
        json.dump(res,open(res_p,'w'),indent=1)
        print(key,len(pk),'frames, offset',inf['offset'],'corr',inf['corr'],flush=True)
if __name__=='__main__': main(sys.argv[1])
