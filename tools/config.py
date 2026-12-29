# SPDX-License-Identifier: GPL-3.0-or-later
"""Paths used by the build tools. Override any of them with environment variables.

DQH_WORK        working folder for caches and intermediate files (default: tools/work)
DQH_ROMFS       extracted RomFS of the Japanese game + 1.0.3 update (only extract_entries.py reads it)
DQH_MAIN        decompressed 'main' executable of update 1.0.3 (build ID 5C598E50...)
DQH_TT_XLSX     translation table workbook (DQ_Heroes_I-II_Translation_Table.xlsx)
DQH_GFX         folder holding rows.json and Final_English_Graphics/ (the rebuilt English textures)
DQH_PS4         folder with the PS4 reference images (ps4_47__0.png font atlas, ps4_144__0.png, ps4_d2_391_0.png, d2_2957_1.png,
                d1_4997/ banners) and movie/PROLOGUE.mp4 (made by tools/make_prologue.sh)
DQH_FONTS       folder with Philosopher TTF files (used by guide_d1.py)
DQH_VARIANT     Undub (default) or Dub
DQH_DUB_WORK    Dub only: folder with the outputs of dub_voice.py and dub_movies.py
"""
import os, sys, pickle
VERSION='1.25'; DATE='2026-12-29'   # one version number for both editions
# Editions: Undub (English text, Japanese voices) and Dub (English text plus the PS4 English voices and movie audio).
# Both are built from the same text, graphics and executable steps; set DQH_VARIANT=Dub for the Dub-only steps.
VARIANTS=('Undub','Dub')
VARIANT=os.environ.get('DQH_VARIANT','Undub')
assert VARIANT in VARIANTS, VARIANT
BUILD_ID='5C598E5025BF97BCEC69E67213B48503'   # main executable of update 1.0.3
TOOLS=os.path.dirname(os.path.abspath(__file__))
REPO=os.path.dirname(TOOLS)
sys.path[:0]=[TOOLS, os.path.join(TOOLS,'lib')]
WORK=os.environ.get('DQH_WORK', os.path.join(TOOLS,'work'))
CACHE_DIR=os.path.join(WORK,'cache')
CACHE=os.path.join(CACHE_DIR,'entries.pkl')
BUILD=os.path.join(WORK,'build')
TRANSLATION=os.path.join(REPO,'translation')
ROMFS=os.environ.get('DQH_ROMFS', os.path.join(WORK,'romfs'))
MAIN_NSO=os.environ.get('DQH_MAIN', os.path.join(WORK,'main_103.bin'))
TT_XLSX=os.environ.get('DQH_TT_XLSX', os.path.join(WORK,'DQ_Heroes_I-II_Translation_Table.xlsx'))
GFX_SET=os.environ.get('DQH_GFX', os.path.join(WORK,'graphics'))
GFX_DIR=os.path.join(GFX_SET,'Final_English_Graphics')
GFX_ROWS=os.path.join(GFX_SET,'rows.json')
PS4_ASSETS=os.environ.get('DQH_PS4', os.path.join(WORK,'ps4'))
PS4_DQH2_ROOT=os.environ.get('DQH_PS4_DQH2', os.path.join(WORK,'ps4_dqh2'))   # extracted PS4 DQH2 uroot (LINKDATA.BIN/IDX), used by fillcols.py
PS4_DQH1_PKG_DIR=os.environ.get('DQH_PS4_DQH1_PKG', os.path.join(WORK,'ps4_dqh1_pkg'))
PS4_DQH1_PKG_PREFIX=os.environ.get('DQH_PS4_DQH1_PREFIX','CUSA02769')
FONTS_DIR=os.environ.get('DQH_FONTS', os.path.join(WORK,'fonts'))
DATA_DIR=os.path.join(REPO,'data' if VARIANT=='Undub' else 'data_dub')   # what the installer of this edition ships as data/
DUB_WORK=os.environ.get('DQH_DUB_WORK', os.path.join(WORK,'dub'))     # Dub: built voice banks (dqh1_e6071_en.bin, dqh2_e186_en.bin) and movie audio (movie/*.dqha)
for _d in (CACHE_DIR,BUILD): os.makedirs(_d,exist_ok=True)

def load_tt():
    """(header, rows) from the translation table workbook; cached as a pickle."""
    pk=os.path.join(CACHE_DIR,'tt_rows.pkl')
    if os.path.exists(pk) and os.path.getmtime(pk)>=os.path.getmtime(TT_XLSX):
        return pickle.load(open(pk,'rb'))
    import openpyxl
    wb=openpyxl.load_workbook(TT_XLSX,read_only=True)
    H=None; rows=[]
    for ws in wb.worksheets:
        it=ws.iter_rows(values_only=True); h=next(it,None)
        if not h or 'ID' not in h or 'English' not in h: continue
        H=h; rows+= [r for r in it if r and r[0]]
    pickle.dump((H,rows),open(pk,'wb'))
    return H,rows
