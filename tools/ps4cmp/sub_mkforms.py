"""PS4 English name forms and grammar flags -> translation/ps4_name_forms_v123.json"""
import sys,json; sys.path[:0]=['/tmp/w','/tmp/w/ps4cmp']
from subload import *
dec=lambda v:v.decode('utf-8','replace') if isinstance(v,bytes) else v
sb=lambda x:x-256 if x>127 else x
def block(p,e,o,n): d=rd(p,ld.idx(B+p+'LINKDATA.IDX')[e][0]+o,n*8); return [[sb(x) for x in d[8*i+2:8*i+7]] for i in range(n)]
G2=[(1,50),(6,200),(11,320),(21,40),(51,300),(46,20),(56,100),(66,100),(76,210),(81,50)]
out={'/dqh1/':{},'/dqh2/':{}}; o=12616072
def vowel(s): return s[:1].lower() in 'aeiou'
for e,n in G2:
    F=block(raw.P2,6075,o,n); o+=8*n; T=raw.tabs(raw.ent(raw.P2,e))[0]['rows']; ok=bad=0
    for i,f in enumerate(F):
        r=[dec(x) for x in T[i]]
        if not r[0]: continue
        if f[1] in(0,1): ok+=(f[1]==vowel(r[0])); bad+=(f[1]!=vowel(r[0]))
        out['/dqh2/'].setdefault(r[0],[]).append([r[6]+r[0],r[4]+r[0],r[3] or r[0],f[0],f[1],f[4]])
    print('@ II',e,n,'vowel flag agrees',ok,'differs',bad)
T=[[dec(x) for x in r] for r in raw.tabs(raw.ent(raw.P1,1))[0]['rows']]
o=12492680
for n in (100,250,100,200,50,100,50,150,200,10,200,150,500,50,50):
    F=block(raw.P1,6229,o,n); o+=8*n; use=[i for i,f in enumerate(F) if f[1] in(0,1) or f[4] in(0,1)]
    if not use: print('@ I block',n,'empty'); continue
    best=[]
    for s in range(0,4500-n):
        nm=[(T[s+i][0],F[i][1]) for i in use]; full=sum(bool(a) for a,_ in nm); hit=sum(bool(a) and v==vowel(a) for a,v in nm); miss=sum((not a) or v!=vowel(a) for a,v in nm); extra=sum(bool(T[s+i][0]) for i in range(n) if i not in use)
        best.append((hit-miss-extra*.2,s,hit,miss,extra))
    best.sort(reverse=True); print('@ I block',n,'used',len(use),'best',best[:2],T[best[0][1]+use[0]][0]); s={100:0,150:1005}.get(n,best[0][1]) if best[0][1]!=855 else 855
    if s==0: print('@ chars',[(T[i][0],F[i][0]) for i in use])
    if s==1005: print('@ materials',sum(vowel(T[s+i][0])==F[i][1] for i in use),'of',len(use))
    for i in use:
        r=T[s+i]
        if r[0]: out['/dqh1/'].setdefault(r[0],[]).append([r[6]+r[0],r[4]+r[0],r[3] or r[0],F[i][0],F[i][1],F[i][4]])
for g in out:
    D={k:v for k,v in out[g].items() if len({tuple(x) for x in v})>1}; print('@',g,'names',len(out[g]),'more than one set of forms',len(D)); [print('  @',k,v) for k,v in list(D.items())[:14]]
    out[g]={k:max(v,key=lambda f:(f[5]>=0,f[4]>=0,f[3]>=0)) for k,v in out[g].items()}
json.dump(out,open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/ps4_name_forms_v123.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
