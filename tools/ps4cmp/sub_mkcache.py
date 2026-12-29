import sys,json,pickle; sys.path.insert(0,'/tmp/w')
from subload import *
need=json.load(open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/entries_needed.json')); out={}
for pre,q in(('/dqh1/','dqh1/'),('/dqh2/','dqh2/')):
    E=ld.idx(B+NS+q+'LINKDATA.IDX'); out[pre]={'idx':E}; miss=[]
    for e in need[pre]:
        o,s,c,f=E[e]
        if s==0: continue
        if o+32+(c if f else s)>PART: miss.append(e); continue
        d=rd(NS+q,o,c if f else s); out[pre][e]=ld.kt_decompress(d) if f else d
    print(pre,len(out[pre])-1,'missing (graphics, other parts)',len(miss),miss[:12])
old=pickle.load(open('/tmp/w/db/cache/entries.pkl','rb'))['/dqh2/']
print('entries that differ from the cached copy',[k for k,v in old.items() if k!='idx' and k in out['/dqh2/'] and out['/dqh2/'][k]!=v],'only in cache',[k for k in old if k not in out['/dqh2/']])
out['/dqh2/'][917]=old[917]
for t in('old','new'): pickle.dump(out,open(f'/tmp/w/trial_{t}/cache/entries.pkl','wb'))
