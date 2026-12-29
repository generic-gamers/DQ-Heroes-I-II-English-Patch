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
"""DRAGON QUEST HEROES I-II (Switch, JP v1.0.3) English patch v1.26 (Undub and Dub editions) - builder.

Builds a LayeredFS mod folder from YOUR OWN dumped RomFS. Needs Python 3.8+ only.

  python apply_patch.py ROMFS_FOLDER [OUTPUT_FOLDER] [--emulator] [--no-english-movies] [--no-exefs] [--exclude GROUP,...]

ROMFS_FOLDER  the extracted RomFS (base game + 1.0.3 update). It must contain
              LINKDATA.BIN, LINKDATA.IDX, dqh1/LINKDATA.BIN, dqh1/LINKDATA.IDX,
              dqh2/LINKDATA.BIN, dqh2/LINKDATA.IDX
OUTPUT_FOLDER where to write the mod (default: DQHeroes_EN_mod next to this script)
--emulator    write the Ryujinx/yuzu-style layout instead of the Atmosphere one
--no-exefs       do not install the executable patch (a diagnostic: the font widths revert to the Japanese ones)
--exclude GROUP,...  diagnostic: leave the listed parts of the game unpatched. GROUP is text, gfx, font, v103 (the four
                    v1.03 texture containers) or dqh1:5571 / dqh2:192 (one archive entry). Example: --exclude v103,text
--no-dub-movies  Dub edition only: keep the Japanese audio in the story movies (the English in-game voices are still
              installed). By default the Dub edition rewrites every story movie with the PS4 English audio, using your own
              Switch movie files (needs dqh1/movie/ and dqh2/movie/ in the RomFS folder, and about 19 GB of free space).
--no-english-movies  keep the original opening/prologue movies. By default the DQH1 opening (mv002), the DQH2 opening
              (OPEN) and the DQH2 prologue are replaced by English-picture versions, because the credits and the
              prophecy text are part of the picture. Needs dqh1/movie/mv002.mp4, dqh2/movie/OPEN.mp4 and
              dqh2/movie/PROLOGUE.mp4 in the RomFS folder unless you use this switch.
"""
import sys, os, json, hashlib, shutil, struct, glob, zlib
TITLE='0100CD3000BDC000'
VERSION='1.26'   # the edition (Undub or Dub) is read from data/manifest.json
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(HERE,'data')
ARCH={'root':'', 'dqh1':'dqh1', 'dqh2':'dqh2'}
def sha256_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def add_parts(nm):
    # the appended data ships in numbered parts (data/dqh1.add.001, .002, ...) to keep each file small
    p=sorted(glob.glob(os.path.join(DATA,nm+'.add.[0-9][0-9][0-9]')))
    return p or [os.path.join(DATA,nm+'.add')]
def loose_parts(rel):
    # whole-file replacements ship as a zlib stream in numbered parts (data/loose/dqh2/movie/PROLOGUE.mp4.z.001, .002, ...)
    return sorted(glob.glob(os.path.join(DATA,'loose',*rel.split('/'))+'.z.[0-9][0-9][0-9]'))
def dub_parts(rel):
    # Dub edition: English movie audio (AAC frames) in numbered parts, data/dub/dqh1/movie/mv003.mp4.dqha.001, ...
    return sorted(glob.glob(os.path.join(DATA,'dub',*rel.split('/'))+'.dqha.[0-9][0-9][0-9]'))
def sha256_parts(parts):
    h=hashlib.sha256()
    for p in parts:
        with open(p,'rb') as f:
            for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def copy_append(src,add,dst,orig_size):
    total=orig_size+sum(os.path.getsize(a) for a in add); done=0; last=-1
    with open(src,'rb') as fi, open(dst,'wb') as fo:
        for b in iter(lambda:fi.read(8<<20),b''):
            fo.write(b); done+=len(b)
            pct=done*100//total
            if pct!=last: print(f'\r    {os.path.basename(dst)} {pct}%',end='',flush=True); last=pct
        for a in add:
            with open(a,'rb') as fa: shutil.copyfileobj(fa,fo,8<<20)
    print(f'\r    {os.path.basename(dst)} 100%   ')
def main():
    args=[a for i,a in enumerate(sys.argv[1:]) if not a.startswith('--') and not (i>0 and sys.argv[i]=='--exclude')]
    emu='--emulator' in sys.argv
    EXC=[]
    if '--exclude' in sys.argv:
        EXC=[x for x in sys.argv[sys.argv.index('--exclude')+1].split(',') if x]
    emv='--no-english-movies' not in sys.argv   # v1.05: English opening/prologue pictures are installed by default (the prophecy text is part of the picture)
    if not args: print(__doc__); sys.exit(1)
    romfs=os.path.abspath(args[0]); out=os.path.abspath(args[1]) if len(args)>1 else os.path.join(HERE,'DQHeroes_EN_mod')
    man=json.load(open(os.path.join(DATA,'manifest.json')))
    dub=man.get('dub_movies',{}) if '--no-dub-movies' not in sys.argv else {}
    # 1. check the source files
    print(f"DQ Heroes I-II English patch v{man.get('version',VERSION)}_{man.get('variant','Undub')}")
    print('Checking your RomFS...')
    for nm,sub in ARCH.items():
        m=man[nm]; idx=os.path.join(romfs,sub,'LINKDATA.IDX'); binp=os.path.join(romfs,sub,'LINKDATA.BIN')
        for p in (idx,binp):
            if not os.path.isfile(p): sys.exit(f'Missing {p}. Point the script at the extracted RomFS folder.')
        if sha256_file(idx)!=m['orig_idx_sha256']: sys.exit(f'{idx} is not the expected Japanese 1.0.0/1.0.3 file (already patched or a different version).')
        if os.path.getsize(binp)!=m['orig_bin_size']: sys.exit(f'{binp} has an unexpected size ({os.path.getsize(binp)}).')
        if sha256_parts(add_parts(nm))!=m['add_sha256']: sys.exit(f'Patch files data/{nm}.add.* are missing or damaged; download them again.')
    # loose files that replace whole RomFS files (e.g. dqh2/movie/PROLOGUE.mp4)
    for rel,f in (man.get('files',{}).items() if emv else []):
        src=loose_parts(rel)
        if not src or sha256_parts(src)!=f['z_sha256']: sys.exit(f'Patch file data/loose/{rel}.z.* is missing or damaged; download it again.')
        orig=os.path.join(romfs,*rel.split('/'))
        if not os.path.isfile(orig): sys.exit(f'Missing {orig}. Point the script at the complete extracted RomFS folder.')
        if os.path.getsize(orig)!=f['orig_size']: print(f'  note: {rel} differs from the expected Japanese file; it will be replaced anyway.')
    # Dub edition: the user's own Switch story movies get the English audio
    for rel,f in dub.items():
        src=os.path.join(romfs,*rel.split('/'))
        if not os.path.isfile(src): sys.exit(f'Missing {src}. The Dub edition needs the movie folders of the RomFS (or use --no-dub-movies).')
        if os.path.getsize(src)!=f['orig_size']: sys.exit(f'{src} has an unexpected size; it is not the Japanese 1.0.0/1.0.3 movie.')
        if sha256_parts(dub_parts(rel))!=f['dqha_sha256']: sys.exit(f'Patch files data/dub/{rel}.dqha.* are missing or damaged; download them again.')
    # 2. write the mod
    if emu: base=os.path.join(out,'mods','contents',TITLE.lower(),'DQHeroes_EN'); rom=os.path.join(base,'romfs'); exe=os.path.join(base,'exefs')
    else:   base=os.path.join(out,'atmosphere'); rom=os.path.join(base,'contents',TITLE,'romfs'); exe=os.path.join(base,'exefs_patches','DQHeroes_EN')
    print('Writing',out)
    for nm,sub in ARCH.items():
        m=man[nm]; d=os.path.join(rom,sub); os.makedirs(d,exist_ok=True)
        newidx=open(os.path.join(DATA,nm+'.idx'),'rb').read()
        skip=set()
        for gname in EXC:
            if ':' in gname:
                a,b=gname.split(':'); 
                if a==nm: skip.add(int(b))
            elif gname=='v103': skip|=set(m.get('v103',[]))
            else: skip|=set(m.get('groups',{}).get(gname,[]))
        if skip:
            orig=open(os.path.join(romfs,sub,'LINKDATA.IDX'),'rb').read(); nb=bytearray(newidx)
            for e in skip: nb[e*32:e*32+32]=orig[e*32:e*32+32]
            newidx=bytes(nb); print(f'    {nm}: {len(skip)} entries left unpatched (--exclude)')
        open(os.path.join(d,'LINKDATA.IDX'),'wb').write(newidx)
        copy_append(os.path.join(romfs,sub,'LINKDATA.BIN'),add_parts(nm),os.path.join(d,'LINKDATA.BIN'),m['orig_bin_size'])
        if os.path.getsize(os.path.join(d,'LINKDATA.BIN'))!=m['new_bin_size']: sys.exit('Size check failed for '+nm)
    for rel in (man.get('files',{}) if emv else []):
        dst=os.path.join(rom,*rel.split('/')); os.makedirs(os.path.dirname(dst),exist_ok=True)
        z=zlib.decompressobj()
        with open(dst,'wb') as fo:
            for part in loose_parts(rel):
                with open(part,'rb') as fp:
                    for b in iter(lambda:fp.read(8<<20),b''): fo.write(z.decompress(b))
            fo.write(z.flush())
        if sha256_file(dst)!=man['files'][rel]['sha256']: sys.exit('Check failed for '+rel)
        print('    '+rel)
    if not emv: print('    (original Switch movies kept: the opening credits and the prologue prophecy stay Japanese)')
    if dub:
        sys.path.insert(0,HERE); import mp4audio
        print(f'  English movie audio ({len(dub)} movies):')
        for i,(rel,f) in enumerate(sorted(dub.items())):
            src=os.path.join(romfs,*rel.split('/')); dst=os.path.join(rom,*rel.split('/')); os.makedirs(os.path.dirname(dst),exist_ok=True)
            if f.get('orig_sha256') and sha256_file(src)!=f['orig_sha256']: sys.exit(f'{src} is not the expected Japanese movie (checksum).')
            pk=mp4audio.read_packets(b''.join(open(p,'rb').read() for p in dub_parts(rel)))
            mp4audio.replace_audio(src,dst,pk)
            if os.path.getsize(dst)!=f['out_size']: sys.exit('Size check failed for '+rel)
            if mp4audio.audio_frames(dst)!=f['frames']: sys.exit('Frame check failed for '+rel)
            print(f'    [{i+1}/{len(dub)}] {rel}')
    if '--no-exefs' in sys.argv: print('    (executable patch skipped)')
    else:
        os.makedirs(exe,exist_ok=True)
        for f in os.listdir(os.path.join(HERE,'exefs')):
            shutil.copyfile(os.path.join(HERE,'exefs',f),os.path.join(exe,f))
    print('\nDone. Copy the contents of', out, 'to', 'your emulator data folder.' if emu else 'the root of your microSD card.')
if __name__=='__main__': main()
