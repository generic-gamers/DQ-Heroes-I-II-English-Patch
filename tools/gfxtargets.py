# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import json,re,collections,sys,pickle,struct
import g1t
R=json.load(open(GFX_ROWS))
C=pickle.load(open(CACHE,'rb'))
def container_offsets(d):
    if len(d)<12: return None
    n=struct.unpack_from('<I',d)[0]
    if not 0<n<100000 or 4+8*n>len(d): return None
    A=struct.unpack_from(f'<{2*n}I',d,4)
    for offs,szs in ((A[:n],A[n:]),(A[0::2],A[1::2])):
        if offs[0]<4+8*n or offs[0]>4+8*n+0x100: continue
        last=0; ok=True
        for o,s in zip(offs,szs):
            if s==0: continue
            if o<last or o+s>len(d): ok=False; break
            last=o+s
        if ok: return list(zip(offs,szs))
    return None
def locate(d, path):
    """absolute offset and bytes of the G1T at container path."""
    base=0
    for k in path:
        co=container_offsets(d[base:])
        o,s=co[k]; base+=o; d2=d[base:base+s]
        d=d[:base+s]
    return base
def find_g1t(d,path):
    base=0; cur=d
    for k in path:
        co=container_offsets(cur); o,s=co[k]; base+=o; cur=cur[o:o+s]
    if cur[:4]!=b'GT1G':
        # some entries wrap a single g1t in a 1-element container
        co=container_offsets(cur)
        if co:
            for i,(o,s) in enumerate(co):
                if cur[o:o+4]==b'GT1G': return base+o, cur[o:o+s], path+[i]
        raise ValueError('no g1t at path')
    return base,cur,path
def parse_target(r):
    t=r['switch_target']; f=r['file']
    m=re.match(r'(dqh[12]) entry (\d+) sub (\d+)',t)
    if m: return ('/'+m.group(1)+'/',int(m.group(2)),[int(m.group(3))],0)
    m=re.match(r'(dqh[12]) entry (\d+) tex(\d+)',t)
    if m: return ('/'+m.group(1)+'/',int(m.group(2)),[],int(m.group(3)))
    m=re.match(r'NSW_(dqh[12])_e(\d+)(?:_part(\d))? tex(\d+)',t)
    if m: return ('/'+m.group(1)+'/',int(m.group(2)),[int(m.group(3))] if m.group(3) else [],int(m.group(4)))
    m=re.match(r'root(?: \(launcher\))? entry (\d+) tex(\d+)',t)
    if m: return ('/',int(m.group(1)),[],int(m.group(2)))
    m=re.match(r'dqh2/LINKDATA.BIN entry (\d+), sub-texture (\d+)',t)
    if m: return ('/dqh2/',int(m.group(1)),[int(m.group(2))],0)
    return None
def targets():
    out=[];skip=collections.Counter()
    for r in R:
        s=r['source']
        if 'eference' in s or 'original, PlayStation' in s: skip['reference']+=1; continue
        pt=parse_target(r)
        if not pt: skip[r['switch_target'][:40]]+=1; continue
        out.append((pt,r))
    return out,skip
if __name__=='__main__':
    T,skip=targets(); print(len(T),skip)
    fm=collections.Counter(); bad=[]
    for (pre,e,path,ti),r in T:
        if e not in C[pre]: bad.append(('missing',pre,e)); continue
        try:
            off,g,p=find_g1t(C[pre][e],path); info=g1t.tex_info(g,ti)
        except Exception as ex: bad.append(('err',pre,e,path,ti,str(ex))); continue
        w,h=map(int,r['size'].split('x'))
        fm[(hex(info['type']),info['mips'])]+=1
        if (w,h)!=(info['w'],info['h']): bad.append(('size',pre,e,path,ti,(w,h),(info['w'],info['h']),r['file']))
    print(fm); print(len(bad))
    for b in bad[:30]: print(b)
