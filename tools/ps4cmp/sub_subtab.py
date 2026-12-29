import sys,struct,numpy as np
sys.path[:0]=['/tmp/w/ps4cmp','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib']
import raw,ld
d=raw.ent(raw.P1,92); c=ld.container(d); t=c[46]; print(len(c),len(t),len(t)//12)
R=[struct.unpack_from('<iiHBB',t,i*12) for i in range(len(t)//12)]
T=raw.tabs(raw.ent(raw.P1,151))[0]['rows']; print(len(T))
import collections; print(collections.Counter(r[3] for r in R),collections.Counter(r[4] for r in R),max(r[2] for r in R if r[2]<9999))
for i in list(range(0,12))+list(range(764,776))+list(range(910,922))+list(range(958,968))+list(range(985,992))+list(range(1740,len(R))): print(i,R[i],T[i][0][:80] if i<len(T) else '--')
