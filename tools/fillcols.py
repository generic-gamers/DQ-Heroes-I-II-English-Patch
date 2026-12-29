# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
"""v1.02: translate Japanese cells the translation table did not cover (extra columns such as abbreviations and
alternate skill names) by taking the PS4 English cell at the same row mapping and column."""
import sys,pickle,re,collections,json; import ld
from textbuild import container_parse, xl_parse, GAME
H,ROWS=load_tt()
T=pickle.load(open(os.path.join(BUILD,'text_entries.pkl'),'rb'))
C=pickle.load(open(CACHE,'rb'))
JP=re.compile('[぀-ヿ一-鿿！-～]')
MAP={}
for r in ROWS:
    if r[4] in('dqh1/LINKDATA.BIN','dqh2/LINKDATA.BIN') and r[5] is not None and r[9] not in (None,'') and r[10] is not None:
        try: MAP[(r[4][:4],int(r[5]),int(r[6]),int(r[7]))]=(int(r[9]),int(r[10]))
        except: pass
def ps4reader(game):
    if game=='dqh2':
        E=ld.idx(os.path.join(PS4_DQH2_ROOT,'LINKDATA.IDX')); f=open(os.path.join(PS4_DQH2_ROOT,'LINKDATA.BIN'),'rb'); return lambda e: ld.entry(None,E[e],f)
    from chain import Game; from ps4_ld import PS4LD
    G=Game(PS4_DQH1_PKG_DIR,PS4_DQH1_PKG_PREFIX); P=PS4LD(G,'LINKDATA'); return P.entry
cache={}
def ps4table(game,pe,rd):
    if (game,pe) not in cache:
        d=rd(pe); tabs=[]
        try: cp=container_parse(d)
        except Exception: cp=None
        for o,s in (cp or [(0,len(d))]):
            x=d[o:o+s]; tabs.append(xl_parse(x,'utf-8') if x[:4]==b'XL\x13\x00' else None)
        cache[(game,pe)]=tabs
    return cache[(game,pe)]
FOUND=[]
for game,pre in [('dqh2','/dqh2/'),('dqh1','/dqh1/')]:
    rd=None; enc=GAME[pre]['enc']
    for e in sorted(k for k in C[pre] if k!='idx'):
        d=T.get((pre,e),C[pre][e])
        if d[:4]==b"GT1G": continue
        try: pairs=container_parse(d)
        except Exception: continue
        if not pairs: continue
        xl=-1
        for ti,(o,s) in enumerate(pairs):
            x=d[o:o+s]
            if x[:4]!=b'XL\x13\x00': continue
            xl+=1; t=xl_parse(x,enc)
            for ri,row in enumerate(t['rows']):
                for ci,(typ,v) in enumerate(zip(t['types'],row)):
                    if typ!=0 or not v: continue
                    sv=v.decode(enc,'replace')
                    if not JP.search(sv): continue
                    m=MAP.get((game,e,xl,ri))
                    if not m: continue
                    if rd is None: rd=ps4reader(game)
                    try:
                        tabs=ps4table(game,m[0],rd); pt=[x for x in tabs if x][0]
                        pv=pt['rows'][m[1]][ci]
                    except Exception: continue
                    if not isinstance(pv,(bytes,bytearray)) or not pv: continue
                    pe=pv.decode('utf-8','replace')
                    if JP.search(pe): continue
                    FOUND.append((game,e,xl,ri,ci,sv,pe))
json.dump(FOUND,open(os.path.join(TRANSLATION,'fillcols.json'),'w'),ensure_ascii=False,indent=0)
print(len(FOUND)); print(collections.Counter((f[0],f[1],f[4]) for f in FOUND))
for f in FOUND[:40]: print(f)
