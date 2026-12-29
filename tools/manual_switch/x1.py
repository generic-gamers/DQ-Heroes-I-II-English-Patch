from jpx import *
inf={}
for g,l in(('dqh1',[5572]+list(range(5620,5664))),('dqh2',[8786]+list(range(8838,8910)))):
    for e in l:
        try:
            d=ent(g,e); im,ti=g1t.decode(d,0); im.save(f'/tmp/m/jp/{g}_{e}.png'); inf[g,e]=(im.size,hex(ti['type']),len(d))
        except Exception as x: print(g,e,repr(x))
import collections; print(collections.Counter(inf.values()))
