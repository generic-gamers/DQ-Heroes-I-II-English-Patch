#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# DQ Heroes I-II English Patch - installer
# Copyright (C) 2026  DQ Heroes I-II English Patch contributors
#
# This program is free software: you can redistribute it and/or modify it under the terms of the
# GNU General Public License as published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version. This program is distributed in the hope that it
# will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License along with this program.
# If not, see <https://www.gnu.org/licenses/>.
"""DRAGON QUEST HEROES I-II (Switch, JP v1.0.3) English patch v2.00 (Undub and Dub editions) - builder.

Builds a LayeredFS mod folder from YOUR OWN dumped RomFS. Needs Python 3.8+ only.
This download holds no game data. The English text is rebuilt from your own Japanese text files
(translation/text_tables_<edition>.json). The edited graphics, the font, the English voices (Dub) and the
English movie data are downloaded from the public assets repository on GitHub while the patch is built,
and every downloaded part is checked against its SHA-256. Downloads are kept in the folder "downloads"
next to this script, so a second run does not download them again.

  python apply_patch.py ROMFS_FOLDER [OUTPUT_FOLDER] [--emulator] [--assets FOLDER] [--download-only]
                        [--no-english-movies] [--no-dub-movies] [--no-exefs] [--exclude GROUP,...]

ROMFS_FOLDER  the extracted RomFS (base game + 1.0.3 update). It must contain
              LINKDATA.BIN, LINKDATA.IDX, dqh1/LINKDATA.BIN, dqh1/LINKDATA.IDX,
              dqh2/LINKDATA.BIN, dqh2/LINKDATA.IDX
OUTPUT_FOLDER where to write the mod (default: DQHeroes_EN_mod next to this script)
--emulator    write the Ryujinx/yuzu-style layout instead of the Atmosphere one
--assets-url URL  download from another address (a mirror of the assets repository)
--assets FOLDER  use a local copy of the assets repository (a clone or its extracted zip) instead of downloading
--download-only  only download (and check) the game data for this edition, then stop; no RomFS needed
--no-exefs       do not install the executable patch (a diagnostic: the font widths revert to the Japanese ones)
--exclude GROUP,...  diagnostic: leave the listed parts of the game unpatched. GROUP is text, gfx, font, voice, v103 (the four
                    v1.03 texture containers) or dqh1:5571 / dqh2:192 (one archive entry). Example: --exclude v103,text
--no-dub-movies  Dub edition only: keep the Japanese audio in the story movies (the English in-game voices are still
              installed). By default the Dub edition rewrites every story movie with the PS4 English audio, using your own
              Switch movie files (needs dqh1/movie/ and dqh2/movie/ in the RomFS folder, and about 19 GB of free space).
--no-english-movies  keep the original opening/prologue movies. By default the DQH1 opening (mv002), the DQH2 opening
              (OPEN) and the DQH2 prologue are replaced by English-picture versions, because the credits and the
              prophecy text are part of the picture. Needs dqh1/movie/mv002.mp4, dqh2/movie/OPEN.mp4 and
              dqh2/movie/PROLOGUE.mp4 in the RomFS folder unless you use this switch.
"""
import sys, os, json, hashlib, shutil, struct, zlib, time, urllib.request, urllib.error
TITLE='0100CD3000BDC000'
VERSION='2.00'   # the edition (Undub or Dub) is read from data/manifest.json
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(HERE,'data')
ARCH={'root':'', 'dqh1':'dqh1', 'dqh2':'dqh2'}
sys.path.insert(0,HERE)
from textlib import apply_entry
# ------------------------------------------------------------------ helpers
def sha256_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def kt_decompress(d):
    cs,n,tot=struct.unpack_from('<III',d,0)
    sizes=struct.unpack_from(f'<{n}I',d,12); p=(12+4*n+127)&~127; out=bytearray()
    for s in sizes:
        raw=min(cs,tot-len(out))
        if s==raw: out+=d[p:p+s]
        else: l=struct.unpack_from('<I',d,p)[0]; out+=zlib.decompress(d[p+4:p+4+l])
        p=(p+s+127)&~127
    return bytes(out)
def kt_compress(data, level=9, chunk=0x80000):
    n=max(1,(len(data)+chunk-1)//chunk); parts=[]
    for i in range(n):
        raw=data[i*chunk:(i+1)*chunk]; z=zlib.compress(raw,level)
        parts.append(raw if 4+len(z)>=len(raw) else struct.pack('<I',len(z))+z)
    out=bytearray(struct.pack('<III',chunk,n,len(data))+b''.join(struct.pack('<I',len(p)) for p in parts))
    for p in parts:
        while len(out)%0x80: out+=b'\0'
        out+=p
    while len(out)%0x80: out+=b'\0'
    return bytes(out)
# ------------------------------------------------------------------ game data from the assets repository
class Assets:
    def __init__(s, man, local=None, url=None):
        s.man=man; s.local=local; a=man['assets']
        s.base=(url or a['url']).rstrip('/')+'/'; s.cache=os.path.join(HERE,'downloads')
    def part_path(s,h,i): return os.path.join(s.cache,'objects',h[:2],f'{h}.{i+1:03d}')
    def fetch_part(s,h,i,want):
        rel=f'objects/{h[:2]}/{h}.{i+1:03d}'
        if s.local:
            p=os.path.join(s.local,*rel.split('/'))
            if not os.path.isfile(p) or sha256_file(p)!=want: sys.exit(f'{p} is missing or damaged in the assets folder.')
            return p
        p=s.part_path(h,i)
        if os.path.isfile(p) and sha256_file(p)==want: return p
        os.makedirs(os.path.dirname(p),exist_ok=True); url=s.base+rel; err=None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'DQH-English-patch/'+VERSION}),timeout=120) as r, open(p+'.tmp','wb') as f:
                    shutil.copyfileobj(r,f,1<<20)
                if sha256_file(p+'.tmp')==want: os.replace(p+'.tmp',p); return p
                err='checksum does not match'
            except (urllib.error.URLError,OSError) as e: err=e
            time.sleep(3*(attempt+1))
        sys.exit(f'Could not download {url} ({err}).\nCheck the internet connection and run again (finished parts are kept), '
                 f'or download the assets repository yourself and use --assets FOLDER.')
    def get(s,h):
        o=s.man['objects'][h]; return [s.fetch_part(h,i,ph) for i,ph in enumerate(o['parts'])]
    def read(s,h):
        b=b''.join(open(p,'rb').read() for p in s.get(h))
        if hashlib.sha256(b).hexdigest()!=h: sys.exit(f'Downloaded object {h} is damaged; delete the downloads folder and run again.')
        return b
    def download_all(s, hashes):
        hs=sorted(set(hashes)); total=sum(s.man['objects'][h]['size'] for h in hs); done=0
        print(f'Game data: {len(hs)} files, {total/1e6:.0f} MB', '(local assets folder)' if s.local else f'from {s.base}')
        for k,h in enumerate(hs):
            s.get(h); done+=s.man['objects'][h]['size']
            print(f'\r    {done*100//max(total,1)}%  ({k+1}/{len(hs)})',end='',flush=True)
        print()
# ------------------------------------------------------------------ main
def main():
    argv=sys.argv[1:]; args=[]; opt={}; i=0
    while i<len(argv):
        a=argv[i]
        if a in ('--exclude','--assets','--assets-url'): opt[a]=argv[i+1] if i+1<len(argv) else ''; i+=2; continue
        if a.startswith('--'): opt[a]=True
        else: args.append(a)
        i+=1
    emu='--emulator' in opt; EXC=[x for x in opt.get('--exclude','').split(',') if x]
    emv='--no-english-movies' not in opt
    man=json.load(open(os.path.join(DATA,'manifest.json')))
    ed=man.get('variant','Undub')
    dub=man.get('dub_movies',{}) if '--no-dub-movies' not in opt else {}
    print(f"DQ Heroes I-II English patch v{man.get('version',VERSION)}_{ed}")
    A=Assets(man, os.path.abspath(opt['--assets']) if opt.get('--assets') else None, opt.get('--assets-url') or None)
    need=[e['object'] for a in man['archives'].values() for e in a['entries'] if 'object' in e]
    need+=[f['object'] for f in man['files'].values()] if emv else []
    need+=[f['object'] for f in dub.values()]
    if '--download-only' in opt:
        A.download_all(need); print('Done. All game data for this edition is downloaded and checked.'); return
    if not args: print(__doc__); sys.exit(1)
    romfs=os.path.abspath(args[0]); out=os.path.abspath(args[1]) if len(args)>1 else os.path.join(HERE,'DQHeroes_EN_mod')
    tables={(t['arch'],t['entry']):t for t in json.load(open(os.path.join(HERE,'translation',f'text_tables_{ed}.json'),encoding='utf-8'))}
    # 1. check the source files
    print('Checking your RomFS...')
    for nm,sub in ARCH.items():
        m=man['archives'][nm]; ip=os.path.join(romfs,sub,'LINKDATA.IDX'); bp=os.path.join(romfs,sub,'LINKDATA.BIN')
        for p in (ip,bp):
            if not os.path.isfile(p): sys.exit(f'Missing {p}. Point the script at the extracted RomFS folder.')
        if sha256_file(ip)!=m['orig_idx_sha256']: sys.exit(f'{ip} is not the expected Japanese 1.0.0/1.0.3 file (already patched or a different version).')
        if os.path.getsize(bp)!=m['orig_bin_size']: sys.exit(f'{bp} has an unexpected size ({os.path.getsize(bp)}).')
    for rel,f in (man['files'].items() if emv else []):
        orig=os.path.join(romfs,*rel.split('/'))
        if not os.path.isfile(orig): sys.exit(f'Missing {orig}. Point the script at the complete extracted RomFS folder (or use --no-english-movies).')
        if os.path.getsize(orig)!=f['orig_size']: print(f'  note: {rel} differs from the expected Japanese file; it will be replaced anyway.')
    for rel,f in dub.items():
        src=os.path.join(romfs,*rel.split('/'))
        if not os.path.isfile(src): sys.exit(f'Missing {src}. The Dub edition needs the movie folders of the RomFS (or use --no-dub-movies).')
        if os.path.getsize(src)!=f['orig_size']: sys.exit(f'{src} has an unexpected size; it is not the Japanese 1.0.0/1.0.3 movie.')
    # 2. download the game data (skipped for parts that are already in the downloads folder)
    A.download_all(need)
    # 3. write the mod
    if emu: base=os.path.join(out,'mods','contents',TITLE.lower(),'DQHeroes_EN'); rom=os.path.join(base,'romfs'); exe=os.path.join(base,'exefs')
    else:   base=os.path.join(out,'atmosphere'); rom=os.path.join(base,'contents',TITLE,'romfs'); exe=os.path.join(base,'exefs_patches','DQHeroes_EN')
    print('Writing',out)
    for nm,sub in ARCH.items():
        m=man['archives'][nm]; d=os.path.join(rom,sub); os.makedirs(d,exist_ok=True)
        oidx=open(os.path.join(romfs,sub,'LINKDATA.IDX'),'rb').read()
        E=[list(struct.unpack_from('<QQQQ',oidx,k)) for k in range(0,len(oidx),32)]
        skip=set()
        for g in EXC:
            if ':' in g:
                a,b=g.split(':')
                if a==nm: skip.add(int(b))
            elif g=='v103': skip|=set(m.get('v103',[]))
            else: skip|=set(e['entry'] for e in m['entries'] if e['group']==g)
        dst=os.path.join(d,'LINKDATA.BIN'); pos=m['orig_bin_size']; n=0
        with open(os.path.join(romfs,sub,'LINKDATA.BIN'),'rb') as fi, open(dst,'wb') as fo:
            done=0
            for b in iter(lambda:fi.read(8<<20),b''):
                fo.write(b); done+=len(b); print(f'\r    {sub or "root"} LINKDATA.BIN {done*100//pos}%',end='',flush=True)
            for e in m['entries']:
                k=e['entry']
                if k in skip: continue
                if 'object' in e: z=A.read(e['object'])
                else:
                    t=tables[(nm,k)]; o=E[k]; fi.seek(o[0]); oz=fi.read(o[2] if o[3] else o[1])
                    old=kt_decompress(oz) if o[3] else oz
                    if hashlib.sha256(old).hexdigest()!=t['orig_sha256']: sys.exit(f'{sub or "root"} entry {k} is not the expected Japanese text.')
                    new=apply_entry(t,old)
                    if hashlib.sha256(new).hexdigest()!=e['sha256']: sys.exit(f'Text check failed for {nm} entry {k}.')
                    z=kt_compress(new) if e['comp'] else new
                while pos%0x200: fo.write(b'\0'); pos+=1
                E[k]=[pos,e['size'],len(z),e['comp']]; fo.write(z); pos+=len(z); n+=1
            while pos%0x200: fo.write(b'\0'); pos+=1
        print(f'\r    {sub or "root"} LINKDATA.BIN 100% ({n} English entries)')
        open(os.path.join(d,'LINKDATA.IDX'),'wb').write(b''.join(struct.pack('<QQQQ',*x) for x in E))
        if not skip and os.path.getsize(dst)!=m['new_bin_size']: print(f'    note: {nm} size {os.path.getsize(dst)} (v1.26: {m["new_bin_size"]}; text compression of this Python may differ, the text itself is checked)')
    for rel,f in (man['files'].items() if emv else []):
        dst=os.path.join(rom,*rel.split('/')); os.makedirs(os.path.dirname(dst),exist_ok=True); z=zlib.decompressobj()
        with open(dst,'wb') as fo:
            for part in A.get(f['object']):
                with open(part,'rb') as fp:
                    for b in iter(lambda:fp.read(8<<20),b''): fo.write(z.decompress(b))
            fo.write(z.flush())
        if sha256_file(dst)!=f['sha256']: sys.exit('Check failed for '+rel)
        print('    '+rel)
    if not emv: print('    (original Switch movies kept: the opening credits and the prologue prophecy stay Japanese)')
    if dub:
        import mp4audio
        print(f'  English movie audio ({len(dub)} movies):')
        for i,(rel,f) in enumerate(sorted(dub.items())):
            src=os.path.join(romfs,*rel.split('/')); dst=os.path.join(rom,*rel.split('/')); os.makedirs(os.path.dirname(dst),exist_ok=True)
            if f.get('orig_sha256') and sha256_file(src)!=f['orig_sha256']: sys.exit(f'{src} is not the expected Japanese movie (checksum).')
            mp4audio.replace_audio(src,dst,mp4audio.read_packets(A.read(f['object'])))
            if os.path.getsize(dst)!=f['out_size']: sys.exit('Size check failed for '+rel)
            if mp4audio.audio_frames(dst)!=f['frames']: sys.exit('Frame check failed for '+rel)
            print(f'    [{i+1}/{len(dub)}] {rel}')
    if '--no-exefs' in opt: print('    (executable patch skipped)')
    else:
        os.makedirs(exe,exist_ok=True)
        for f in os.listdir(os.path.join(HERE,'exefs')):
            shutil.copyfile(os.path.join(HERE,'exefs',f),os.path.join(exe,f))
    print('\nDone. Copy the contents of', out, 'to', 'your emulator data folder.' if emu else 'the root of your microSD card.')
if __name__=='__main__': main()
