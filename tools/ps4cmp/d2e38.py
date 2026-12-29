# DQH2 window 0x8f2ec0 (entry 38 texts, PS4 0x8f6efb): build 38 allows 3 lines as the PS4 (build 37: 2). Old and new program, every text.
from d2five import *
E={k:Emu(ips(p)) for k,p in (('build 37','/tmp/w/port/internal_37.ips'),('build 38','/tmp/w/port/internal_38.ips'))}
T=S(38,0)+S(38,1)+S(38,2)
print('texts',len(T))
for k,e in E.items():
    R=[(run(e,0x8f2ec0,30.,8.,0.,r[8]),r) for r in T if r[8]]
    print(k,'lines',dict(collections.Counter(x[0][0] for x in R)),'widest',round(max(x[0][1] for x in R)),'smallest letter height',round(min(x[0][2] for x in R if x[0][0]),1),'shrunk (letters < 29 px)',sum(1 for x in R if x[0][0] and x[0][2]<29))
