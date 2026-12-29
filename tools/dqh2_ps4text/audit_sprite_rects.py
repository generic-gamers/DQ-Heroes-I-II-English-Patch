from ent import *; from rects import tables,I
import numpy as np
S=tables(I,0xe00000,0x1840000)
from PIL import ImageDraw
for g in ('root','dqh1','dqh2'):
    for k in M[g]['groups']['gfx']:
        if g=='dqh1' and k>5573 or g=='dqh2' and k>8831: continue
        d=entry(g,k)
        if not d or d[:4]!=b'GT1G': continue
        n=struct.unpack_from('<I',d,16)[0]; sz=[(lambda i:(i['w'],i['h']))(g1t.tex_info(d,t)) for t in range(n)]
        for o,L in S:
            ts={r[0]:(r[6],r[7]) for r in L}
            if o==0x1006c48: continue
            if max(ts)+1>n or any(sz[t]!=ts[t] for t in ts) or max(ts)+1<n-1: continue
            if (o<0x1040000 and o>0x1015000)!=(g=='dqh1') and o>0x1015000: continue
            for t in ts:
                a=np.asarray(tex(d,t))[:,:,3]>60; m=np.zeros_like(a)
                for r in L:
                    if r[0]==t: m[r[3]:r[3]+r[5],r[2]:r[2]+r[4]]=1
                out=(a&~m).sum()
                # ink running through rectangle borders on both sides
                cut=[]
                for r in L:
                    if r[0]!=t: continue
                    x,y,w,h=r[2:6]
                    c=0
                    if x>0: c+=(a[y:y+h,x]&a[y:y+h,x-1]).sum()
                    if x+w<a.shape[1]: c+=(a[y:y+h,x+w-1]&a[y:y+h,x+w]).sum()
                    if c>6: cut.append((r[1],int(c)))
                if out>30 or cut: print(g,k,hex(o),'tex',t,'ink outside rects',int(out),'cut',cut[:12])
