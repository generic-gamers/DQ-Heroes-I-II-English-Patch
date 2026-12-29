# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys,pickle,json,collections,numpy as np; import g1t, etcpak
from bleed import bleed
from PIL import Image
from gfxtargets import targets, find_g1t
C=pickle.load(open(CACHE,'rb'))
FS=os.path.join(GFX_DIR,'')
T,_=targets()
jobs=[]
for (pre,e,path,ti),r in T:
    f=FS+r['file']
    if pre=='/dqh1/' and e==5572: f=os.path.join(BUILD,'D1-03_guide_switch_layout.png')
    jobs.append((pre,e,path,ti,f,r['folder']))
jobs.append(('/dqh1/',98,[],0,os.path.join(PS4_ASSETS,'ps4_144__0.png'),'Title menu (DQH1)'))
jobs.append(('/dqh2/',915,[],0,os.path.join(PS4_ASSETS,'ps4_d2_391_0.png'),'Title menu (DQH2)'))
# v1.01
jobs.append(('/dqh2/',915,[],2,os.path.join(PS4_ASSETS,'ps4_d2_391_2.png'),'Hero select banner (DQH2)'))
_N=os.path.join(GFX_DIR,'D1-08_Boot anti-piracy notice (ご注意)/NSW_dqh1_e80_tex0.png')
jobs.append(('/',3,[],0,_N,'Boot notice (launcher)'))
jobs.append(('/dqh2/',896,[],0,_N,'Boot notice (DQH2)'))
# v1.02: remaining Japanese textures with PS4 English twins
_R=os.path.join(PS4_ASSETS,'')
for pre,e,k,f,lab in [('/dqh1/',98,2,'d1_144_2.png','Quest cards (DQH1 title menu)'),('/dqh1/',5573,0,'d1_5007_0.png','Battle results labels (DQH1)'),
    ('/dqh1/',82,0,'d1_120_0.png','KOEI TECMO logo (DQH1)'),('/dqh2/',898,0,'d2_368_0.png','KOEI TECMO logo (DQH2)'),('/',5,0,'d2_368_0.png','KOEI TECMO logo (launcher)'),
    ('/dqh2/',8768,4,'d2_4124_4.png','To Do label (DQH2)'),('/dqh2/',8769,0,'d2_8769_0_comp.png','Monster Minions / Chat labels (DQH2)'),
    ('/dqh2/',8774,0,'d2_4138_0.png','Confirm label (DQH2)'),('/dqh2/',8787,0,'d2_4166_0.png','Battle results labels (DQH2)')]:
    jobs.append((pre,e,[],k,os.path.join(_R,f),lab))
# v1.03: DQH1 Thwack message-box effect, PS4 English dqh1 e3736 sub39 scaled 1024x256 -> 512x128
jobs.append(('/dqh1/',4282,[39],0,os.path.join(_R,'d1_3736_39.png'),'DQH1 Thwack message-box effect'))
# 29 Dec 2026: manual pages and tutorial pictures with Switch buttons (tools/manual_switch); these replace the PS4 pictures above
import glob,re
for f in sorted(glob.glob(os.path.join(os.environ.get('DQH_MANUAL_SWITCH',os.path.join(GFX_SET,'Manual_Switch_Buttons')),'NSW_*.png'))):
    m=re.fullmatch(r'NSW_(dqh\d)_e(\d+)_(tex0|sub(\d+))\.png',os.path.basename(f)); jobs.append((f'/{m[1]}/',int(m[2]),[int(m[4])] if m[4] else [],0,f,'Manual pages with Switch buttons'))
# 29 Dec 2026: last Japanese labels of the interface sheets (tools/battle_labels)
LABELS=[]
for f in sorted(glob.glob(os.path.join(os.environ.get('DQH_BATTLE_LABELS',os.path.join(GFX_SET,'Battle_Labels')),'NSW_*.png'))):
    m=re.fullmatch(r'NSW_(dqh1|dqh2|root)_e(\d+)_(?:tex(\d+)|sub(\d+))\.png',os.path.basename(f)); _p={'root':'/'}.get(m[1],f'/{m[1]}/')
    if m[3]: jobs.append((_p,int(m[2]),[],int(m[3]),f,'Interface labels'))
    else: LABELS.append((_p,int(m[2]),int(m[4]),0,f,'Interface labels'))
def encode(img,info):
    w,h=info['w'],info['h']
    if img.size!=(w,h): raise ValueError(f'size {img.size} vs {(w,h)}')
    a=np.asarray(img.convert('RGBA')).copy()
    t=info['type']
    if t in (0x5b,0x59):
        a=bleed(a)
    a=np.ascontiguousarray(a)
    if t==0x01: return a.tobytes()
    if t==0x5b: return etcpak.compress_bc3(a.tobytes(),w,h)
    if t==0x59:
        if (a[:,:,3]<250).any(): print('  note: BC1 target has transparency',info)
        return etcpak.compress_bc1(a.tobytes(),w,h)
    raise ValueError('format %x'%t)
OUT={}; LOG=[]
for pre,e,path,ti,f,folder in jobs:
    key=(pre,e)
    if key not in OUT: OUT[key]=bytearray(C[pre][e])
    d=OUT[key]
    off,g,p=find_g1t(bytes(d),path); info=g1t.tex_info(g,ti)
    data=encode(Image.open(f),info)
    o=off+info['data']
    # the slot size must match exactly (same format, size, one mip level)
    nxt=len(g)
    plat,offs=g1t.header(g)
    if ti+1<len(offs): nxt=offs[ti+1]
    assert info['data']+len(data)<=nxt, (pre,e,ti,info['data'],len(data),nxt)
    d[o:o+len(data)]=data
    LOG.append((pre,e,tuple(path),ti,hex(info['type']),info['w'],info['h'],folder))
# Textures inside KT-compressed sub-entries of a count container ((offset,size) pairs, packed back to back).
# Each sub-entry is decompressed, the texture replaced, then recompressed with its own chunk size.
import struct, ld as LDm
from kt import kt_compress
SUBJOBS=[('/dqh2/',192,280,0,os.path.join(_R,'d2_2952_280.png'),'DQH2 Thwack message-box effect (PS4 English dqh2 e2952 sub280, scaled to 512x128)'),
         ('/dqh2/',906,1,0,os.path.join(_R,'d2_2957_1.png'),'DQH2 title logo (PS4 English, dqh2 e2957 sub1)')]
# DQH1 stage-title, battle-objective and tutorial banners: PS4 English dqh1 e4997 has the same 330-slot layout.
# Slots 54/60/88 are unused on PS4 (still Japanese there) and were rebuilt from PS4 letters (see docs).
for _k in json.load(open(os.path.join(_R,'d1_4997','subs.json'))):
    SUBJOBS.append(('/dqh1/',5571,_k,0,os.path.join(_R,'d1_4997','%03d.png'%_k),'DQH1 banners (PS4 English, dqh1 e4997)'))
SUBJOBS+=LABELS
def cont_parse(d):
    n=struct.unpack_from('<I',d)[0]; p=struct.unpack_from(f'<{2*n}I',d,4)
    return [d[p[2*i]:p[2*i]+p[2*i+1]] for i in range(n)]
def cont_build(subs):
    n=len(subs); out=bytearray(struct.pack('<I',n)); o=4+8*n
    for s in subs: out+=struct.pack('<II',o,len(s)); o+=len(s)
    for s in subs: out+=s
    return bytes(out)
SUBS={}
for pre,e,k,ti,f,folder in SUBJOBS:
    key=(pre,e)
    if key not in SUBS: SUBS[key]=cont_parse(bytes(OUT.get(key,C[pre][e])))
    subs=SUBS[key]; chunk=struct.unpack_from('<I',subs[k])[0]
    g=bytearray(LDm.kt_decompress(subs[k])); info=g1t.tex_info(bytes(g),ti)
    data=encode(Image.open(f),info); g[info['data']:info['data']+len(data)]=data
    subs[k]=kt_compress(bytes(g),chunk=chunk)
    LOG.append((pre,e,(k,),ti,hex(info['type']),info['w'],info['h'],folder))
for key,subs in SUBS.items(): OUT[key]=bytearray(cont_build(subs))
pickle.dump({k:bytes(v) for k,v in OUT.items()},open(os.path.join(BUILD,'gfx_entries.pkl'),'wb'))
json.dump(LOG,open(os.path.join(BUILD,'gfx_log.json'),'w'),indent=0)
print('textures',len(LOG),'entries',len(OUT)); print(collections.Counter(l[0] for l in LOG))
