#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition, step 1 (run on the computer that holds the game files; Python 3.8+, standard library only).

Copies the audio tracks out of the PS4 and Switch story movies into small files, so that only the audio (about
1.6 GB in all) has to be moved for the Dub build instead of about 45 GB of video. For each Switch movie it also keeps
the MP4 header (everything before the media data), the file size and its SHA-256, which the build uses to plan the
audio swap and the installer uses to check the user's movie.

  python dub_extract.py PS4_DQH1_FOLDER PS4_DQH2_FOLDER SWITCH_ROMFS_FOLDER OUTPUT_FOLDER

PS4_DQH1_FOLDER      the extracted CUSA02769 folder (holds movie/mv0NN_scenario.mp4)
PS4_DQH2_FOLDER      the extracted CUSA06740 folder (holds movie/EVNN.mp4)
SWITCH_ROMFS_FOLDER  the extracted Switch RomFS (holds dqh1/movie/ and dqh2/movie/)
OUTPUT_FOLDER        where to write the .aud files (about 1.6 GB)
"""
import os, sys, json, struct, hashlib, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mp4audio import read_moov, tracks, table, find
def asc(moov, tr):
    o,sz=tr[b'stsd']; b=moov[o:o+sz]; i=b.find(b'esds')
    if i<0: return None
    p=i+4+4; assert b[p]==3
    def ln(p):
        n=0
        for _ in range(4):
            c=b[p]; p+=1; n=(n<<7)|(c&0x7f)
            if not c&0x80: break
        return n,p
    _,p=ln(p+1); p+=3; assert b[p]==4; _,p=ln(p+1); p+=13; assert b[p]==5; n,p=ln(p+1); return b[p:p+n].hex()
def extract(src, dst, keep_head):
    mo,moov=read_moov(src,front=keep_head); T=tracks(moov); info={'tracks':[]}
    with open(src,'rb') as f, open(dst,'wb') as g:
        hdr_pos=None; body=[]
        for tr in T:
            if tr['type']!=b'soun': continue
            sizes,co,per,w=table(moov,tr); k=0; data=bytearray()
            for off,n in zip(co,per):
                f.seek(off); data+=f.read(sum(sizes[k:k+n])); k+=n
            body.append(bytes(data)); info['tracks'].append({'asc':asc(moov,tr),'sizes':sizes})
        head=b''
        if keep_head:
            f.seek(0); b=f.read(mo+len(moov)+64*1024)
            p=mo+len(moov)
            while p+8<=len(b):
                sz,t=struct.unpack_from('>I4s',b,p)
                if t==b'mdat': break
                p+=sz if sz else 8
            head=b[:p]
        info['head']=len(head)
        j=json.dumps(info).encode(); g.write(b'DQHX'+struct.pack('<I',len(j))+j+head)
        for d in body: g.write(d)
def sha256(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def main():
    if len(sys.argv)<5: print(__doc__); sys.exit(1)
    d1,d2,rom,out=sys.argv[1:5]; os.makedirs(out,exist_ok=True); index={}
    jobs=[]
    for p in sorted(glob.glob(os.path.join(d1,'movie','mv0*_scenario.mp4'))): jobs.append(('ps4/dqh1/'+os.path.basename(p),p,False))
    for p in sorted(glob.glob(os.path.join(d2,'movie','*.mp4'))): jobs.append(('ps4/dqh2/'+os.path.basename(p),p,False))
    for g in ('dqh1','dqh2'):
        for p in sorted(glob.glob(os.path.join(rom,g,'movie','*.mp4'))): jobs.append((f'nsw/{g}/'+os.path.basename(p),p,True))
    for i,(rel,p,head) in enumerate(jobs):
        dst=os.path.join(out,rel.replace('/','__')+'.aud')
        print(f'[{i+1}/{len(jobs)}] {rel}',flush=True)
        try: extract(p,dst,head)
        except Exception as ex: print('   skipped:',ex); continue
        index[rel]={'size':os.path.getsize(p),'sha256':sha256(p) if head else None,'aud':os.path.basename(dst)}
    json.dump(index,open(os.path.join(out,'index.json'),'w'),indent=1)
    print('Done:',len(index),'movies. Output:',out)
if __name__=='__main__': main()
