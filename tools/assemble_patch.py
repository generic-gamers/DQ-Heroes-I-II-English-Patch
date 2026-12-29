# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,struct,hashlib,json,os
from kt import kt_compress
C=pickle.load(open(CACHE,'rb'))
parts={}
for name in ['text_entries','font_entries','gfx_entries']:
    for k,v in pickle.load(open(f'{BUILD}/{name}.pkl','rb')).items():
        assert k not in parts,(k,name); parts[k]=v
# v1.23: messages with PS4 name forms (first byte 02) are unreadable without the routine of tools/namefmt in the program patch
_ip=os.path.join(REPO,'exefs',BUILD_ID+'.ips')
if any(isinstance(v,(bytes,bytearray)) and b'\0\x02' in v for k,v in parts.items() if k in (('/dqh1/',3),('/dqh2/',36))):
    assert struct.pack('>IH',0x8a4c4c+0x100,4) in open(_ip,'rb').read() and struct.pack('>IH',0x14d3d0+0x100,4) in open(_ip,'rb').read(),'the program patch has no name routine (tools/namefmt); build it first or set DQH_NAMEFORMS=0'
# Dub edition: the English voice banks replace the Switch voice banks (both stored uncompressed, like the originals)
DUB_BANKS={('/dqh1/',6071):'dqh1_e6071_en.bin',('/dqh2/',186):'dqh2_e186_en.bin'}
if VARIANT=='Dub':
    for k,fn in DUB_BANKS.items():
        assert k not in parts; parts[k]=open(os.path.join(DUB_WORK,fn),'rb').read()
    # English battle shouts and short voice lines: rebuilt Switch wave banks (tools/dub/dub_wavebanks.py)
    import glob as _g
    for f in sorted(_g.glob(os.path.join(DUB_WORK,'wavebanks','dqh[12]_e*.bin'))):
        b=os.path.basename(f); k=('/'+b[:4]+'/',int(b[6:11]))
        assert k not in parts, k; parts[k]=open(f,'rb').read(); DUB_BANKS[k]=b
    # cutscene subtitles and display times of the PS4 English version (assemble_text.py); the Undub follows the Japanese voices
    for k,v in pickle.load(open(f'{BUILD}/dub_subtitle_entries.pkl','rb')).items():
        assert k in parts,k; parts[k]=v
ORIG={'/dqh1/':3261524480,'/dqh2/':3740846848,'/':49094144}
NAME={'/dqh1/':'dqh1','/dqh2/':'dqh2','/':'root'}
os.makedirs(DATA_DIR,exist_ok=True)
man={}
for pre in ['/dqh1/','/dqh2/','/']:
    E=[list(e) for e in C[pre]['idx']]
    idx_orig=b''.join(struct.pack('<QQQQ',*e) for e in C[pre]['idx'])
    pos=ORIG[pre]; blob=bytearray(); n=0
    for (p,e),raw in sorted(parts.items()):
        if p!=pre: continue
        assert raw!=C[pre].get(e), (pre,e,'unchanged')
        # Entries stored uncompressed in the original (IDX flag 0) must stay uncompressed: marking them
        # compressed makes the game's zlib task overflow its buffer (hard crash after the opening movie).
        was_stored = C[pre]['idx'][e][3]==0
        z = raw if was_stored else kt_compress(raw)
        while (pos+len(blob))%0x200: blob+=b'\0'
        off=pos+len(blob); blob+=z
        E[e]=[off,len(raw),len(z),0 if was_stored else 1]; n+=1
    while (pos+len(blob))%0x200: blob+=b'\0'
    idx_new=b''.join(struct.pack('<QQQQ',*e) for e in E)
    nm=NAME[pre]
    open(f'{DATA_DIR}/{nm}.idx','wb').write(idx_new)
    import glob
    for old in glob.glob(f'{DATA_DIR}/{nm}.add*'): os.remove(old)
    PART=25_000_000   # split so that every file stays well under GitHub's 100 MB limit
    for k in range(0,len(blob),PART):
        open(f'{DATA_DIR}/{nm}.add.%03d'%(k//PART+1),'wb').write(blob[k:k+PART])
    man[nm]=dict(entries=n,orig_bin_size=ORIG[pre],append_size=len(blob),new_bin_size=ORIG[pre]+len(blob),
                 orig_idx_sha256=hashlib.sha256(idx_orig).hexdigest(),new_idx_sha256=hashlib.sha256(idx_new).hexdigest(),
                 add_sha256=hashlib.sha256(blob).hexdigest())
    print(nm,n,'entries, append',len(blob))
# Loose RomFS files that replace a whole file (shipped in data/loose/, copied by the installer)
import shutil
LOOSE={'dqh2/movie/PROLOGUE.mp4':(os.path.join(PS4_ASSETS,'movie','PROLOGUE.mp4'),29904425),
       'dqh1/movie/mv002.mp4':(os.path.join(PS4_ASSETS,'movie','mv002.mp4'),231118029),     # DQH1 opening (English credits and logo)
       'dqh2/movie/OPEN.mp4':(os.path.join(PS4_ASSETS,'movie','OPEN.mp4'),224290462)}       # DQH2 opening (English credits and logo)
man['files']={}
for rel,(src,orig_size) in LOOSE.items():
    dst=os.path.join(DATA_DIR,'loose',*rel.split('/')); os.makedirs(os.path.dirname(dst),exist_ok=True)
    for old in glob.glob(dst+'*'): os.remove(old)
    # stored as a zlib stream in numbered parts: some file-transfer tools rewrite anything that looks like an MP4
    import zlib
    raw=open(src,'rb').read(); zs=zlib.compress(raw,9); LPART=15_000_000
    for k in range(0,len(zs),LPART): open(dst+'.z.%03d'%(k//LPART+1),'wb').write(zs[k:k+LPART])
    man['files'][rel]=dict(sha256=hashlib.sha256(raw).hexdigest(),size=len(raw),orig_size=orig_size,z_sha256=hashlib.sha256(zs).hexdigest())
    print('loose',rel,len(raw))
# entry groups for the installer's --exclude diagnostic option
TXT=pickle.load(open(f'{BUILD}/text_entries.pkl','rb')); FNT=pickle.load(open(f'{BUILD}/font_entries.pkl','rb')); GFX=pickle.load(open(f'{BUILD}/gfx_entries.pkl','rb'))
for pre in ['/dqh1/','/dqh2/','/']:
    g={}
    for nm2,dd in (('text',TXT),('font',FNT),('gfx',GFX)):
        g[nm2]=sorted(e for (p2,e) in dd if p2==pre)
    man[NAME[pre]]['groups']=g
    man[NAME[pre]]['v103']=[e for e in (5571,4282,192,906) if (pre,e) in parts]
    if VARIANT=='Dub': man[NAME[pre]]['groups']['voice']=sorted(e for (p2,e) in DUB_BANKS if p2==pre)
# Dub edition: English movie audio, swapped into the user's own Switch movies by the installer (mp4audio.py)
if VARIANT=='Dub':
    MV=json.load(open(os.path.join(DUB_WORK,'movies.json')))
    man['dub_movies']={}
    for rel,m in sorted(MV.items()):
        src=os.path.join(DUB_WORK,'movie',m['packets']); raw=open(src,'rb').read()
        dst=os.path.join(DATA_DIR,'dub',*rel.split('/'))+'.dqha'; os.makedirs(os.path.dirname(dst),exist_ok=True)
        for old in glob.glob(dst+'.[0-9]*'): os.remove(old)
        for k in range(0,len(raw),PART): open(dst+'.%03d'%(k//PART+1),'wb').write(raw[k:k+PART])
        man['dub_movies'][rel]=dict(frames=m['frames'],orig_size=m['orig_size'],orig_sha256=m['orig_sha256'],
                                    out_sha256=m['out_sha256'],out_size=m['out_size'],dqha_sha256=hashlib.sha256(raw).hexdigest())
    print('dub movies',len(MV))
man={'version':VERSION,'variant':VARIANT,'date':DATE,**man}
json.dump(man,open(os.path.join(DATA_DIR,'manifest.json'),'w'),indent=1)
