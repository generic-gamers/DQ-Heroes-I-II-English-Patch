# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,re,collections
from xl import parse, find_all
C=pickle.load(open(CACHE,'rb'))
T=pickle.load(open(os.path.join(BUILD,'text_entries.pkl'),'rb'))
ENC={'/dqh1/':'cp932','/dqh2/':'utf-8'}
PH=re.compile(r'%[#0-9]*[sdw]')
stats=collections.Counter(); issues=[]
TIMING={('/dqh1/',58),('/dqh2/',122)}   # subtitle timing tables (subtitle_events.py), no text
for (pre,e),nd in T.items():
    if (pre,e) in TIMING: continue
    od=C[pre][e]; enc=ENC[pre]
    po=find_all(od); pn=find_all(nd)
    assert len(po)==len(pn),(pre,e)
    for a,b in zip(po,pn):
        to,ro=parse(od[a:],enc); tn,rn=parse(nd[b:],enc)
        assert to==tn and len(ro)==len(rn)
        for r0,r1 in zip(ro,rn):
            for v0,v1 in zip(r0,r1):
                if isinstance(v0,str):
                    if '�' in v1: issues.append(('decode',pre,e,v1[:40]))
                    p0=[m.group(0) for m in PH.finditer(v0)]; p1=[m.group(0) for m in PH.finditer(v1)]
                    if v1=='%d%% completed': p1=[]              # number filled in by tools/namefmt (rate)
                    if p1!=p0[:len(p1)]: issues.append(('placeholder',pre,e,p0,p1,v1[:60]))
                    if v0!=v1: stats['changed']+=1
                    if re.search('[぀-ヿ一-鿿]',v1) and v0!=v1: issues.append(('jp left',pre,e,v1[:40]))
                    if '\x1b' in v1:
                        for m in re.finditer('\x1b(.)',v1):
                            if m.group(1) not in 'CRPSMK': issues.append(('code',pre,e,m.group(1),v1[:50]))
                else:
                    if v0!=v1: issues.append(('nonstring changed',pre,e))
print(stats, len(issues)); print(collections.Counter(i[0] for i in issues))
for i in issues[:15]: print(i)
