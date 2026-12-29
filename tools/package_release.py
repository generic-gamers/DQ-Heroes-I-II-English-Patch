# SPDX-License-Identifier: GPL-3.0-or-later
"""Release zips for one edition: python package_release.py OUT_FOLDER   (edition from DQH_VARIANT)

Files are grouped into parts of at most 95 MB: DQH_English_<Edition>_v<VERSION>_partN.zip. Every part unpacks into
the same folder; the installer needs all of them."""
import os, sys, zipfile, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
LIMIT=95_000_000
def files():
    out=[('exefs/'+f, os.path.join(REPO,'exefs',f)) for f in sorted(os.listdir(os.path.join(REPO,'exefs')))]
    for p in sorted(glob.glob(os.path.join(DATA_DIR,'**','*'),recursive=True)):
        if os.path.isfile(p): out.append(('data/'+os.path.relpath(p,DATA_DIR).replace(os.sep,'/'),p))
    for rel in ['apply_patch.py','apply_patch_switch.bat','apply_patch_emulator.bat','CHANGELOG.md','README.md','docs/TECHNICAL.md','docs/STYLE_RULES.md',
                'translation/pairfix.json','translation/opus_v112.json','translation/fit_v116.json',
                'docs/RAGNAR_BROGUE_STYLE.md','docs/DQH2_Slot_Expansion_Plan.md','translation/ragnar_brogue_v118.json','translation/healix_slime_v118.json','translation/healie_name_v119.json','translation/healie_name_v120.json','translation/ps4_full_v121.json','translation/menu_pad_v122.json','docs/PS4_Text_Changes_v1.23.xlsx','translation/ps4_exact_v123.json','translation/ps4_name_forms_v123.json','translation/ps4_name_messages_v123.json','translation/ps4_notice_rows_v123.json','translation/ps4_subtitle_events_v123.json','translation/ps4_subtitle_times_en_v123.json','translation/switch_name_forms_v123.json','translation/switch_terms_v125.json','tools/dqh2_slots.py','homemenu/make_home_menu_files.py']:
        out.append((rel,os.path.join(REPO,rel)))
    if VARIANT=='Dub': out.append(('mp4audio.py',os.path.join(TOOLS,'dub','mp4audio.py')))
    if VARIANT=='Dub': out.append(('docs/Dub_Remaining_Japanese_Voice.md',os.path.join(REPO,'docs','Dub_Remaining_Japanese_Voice.md')))
    return out
def main(dst):
    """One zip per edition (DQH_English_Undub.zip / DQH_English_Dub.zip, chosen by DQH_VARIANT) for the GitHub release."""
    os.makedirs(dst,exist_ok=True)
    for old in glob.glob(os.path.join(dst,f'DQH_English_{VARIANT}*.zip')): os.remove(old)
    F=files(); small=[f for f in F if not f[0].startswith('data/')]; big=[f for f in F if f[0].startswith('data/')]
    zp=os.path.join(dst,f'DQH_English_{VARIANT}.zip')
    with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,allowZip64=True) as z:
        for arc,p in small+big: z.write(p,arc)
    print(os.path.basename(zp),os.path.getsize(zp))
    if os.path.getsize(zp)>=2*1024**3: print('WARNING: larger than the 2 GiB GitHub release asset limit')
def parts(dst):
    """Split zips (under 95 MB each) of one edition, for transferring the release where files are size-limited;
    merge_release_parts.py turns them into the single release zip."""
    os.makedirs(dst,exist_ok=True)
    for old in glob.glob(os.path.join(dst,f'DQH_English_{VARIANT}_v{VERSION}_part*.zip')): os.remove(old)
    F=files(); small=[f for f in F if not f[0].startswith('data/')]; big=[f for f in F if f[0].startswith('data/')]
    pts=[[]]; size=0
    for arc,p in small+big:
        s=os.path.getsize(p)
        if pts[-1] and size+s>LIMIT: pts.append([]); size=0
        pts[-1].append((arc,p)); size+=s
    for i,pt in enumerate(pts):
        zp=os.path.join(dst,f'DQH_English_{VARIANT}_v{VERSION}_part{i+1}.zip')
        with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
            for arc,p in pt: z.write(p,arc)
        print(os.path.basename(zp),os.path.getsize(zp))
def source(dst):
    """Source code zip: the repository without the built patch data (data/, data_dub/) and local work folders."""
    os.makedirs(dst,exist_ok=True)
    skip_dirs={'data','data_dub','__pycache__','work','build','DQHeroes_EN_mod','atmosphere','mods','.git'}
    zp=os.path.join(dst,'DQH_English_Source.zip')
    with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
        for root,dirs,fs in os.walk(REPO):
            dirs[:]=sorted(d for d in dirs if d not in skip_dirs)
            for f in sorted(fs):
                if f.endswith('.pyc') or f.endswith('.zip'): continue
                p=os.path.join(root,f); z.write(p,os.path.relpath(p,REPO).replace(os.sep,'/'))
    print(os.path.basename(zp),os.path.getsize(zp))
if __name__=='__main__':
    if sys.argv[1]=='--source': source(sys.argv[2])
    elif sys.argv[1]=='--parts': parts(sys.argv[2])
    else: main(sys.argv[1])

