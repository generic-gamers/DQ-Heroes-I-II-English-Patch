from full2 import *
import numpy as np, sys
def key(t): return re.sub(r'[^a-z0-9]+','',bare(t or '').lower())
JUNK={'unused','notused',''}
T=collections.defaultdict(lambda:collections.defaultdict(dict)); REL=collections.defaultdict(collections.Counter)
for r in OLD:
    if r[1] not in PS: continue
    try: i=int(r[7])
    except: continue
    T[(r[1],str(r[5]))][str(r[8])][i]=r
    if r[9] and str(r[9])!='None': REL[(r[1],str(r[5]))][str(r[9])]+=1
out=[]
for (g,e),cols in T.items():
    if (g,e) in (('DQ Heroes','101'),('DQ Heroes II','917')) or not REL[(g,e)]: continue
    e4=REL[(g,e)].most_common(1)[0][0]
    pc=collections.defaultdict(dict)
    for k,v in PS[g].items():
        if str(k[0])==e4 and str(k[1])=='0' and len(k)>=4 and isinstance(k[2],int): pc[str(k[3])][k[2]]=v
    # one alignment per table from all columns together
    pair={}
    for c,rows in cols.items():
        fs={key(fe(r)[0]) for r in rows.values()}
        b=max(pc,key=lambda q:len(fs&{key(v) for v in pc[q].values()}),default=None)
        if b and len(fs&{key(v) for v in pc[b].values()})>0: pair[c]=b
    if not pair: print('!! no pairing',g,e,e4); continue
    M=max(max(x) for x in cols.values())+1; N=max(max(pc[b]) for b in pair.values())+1
    SW=[[key(fe(cols[c][j])[0]) if j in cols[c] else '' for c in pair] for j in range(M)]
    PK=[[key(pc[b].get(i,'')) for b in pair.values()] for i in range(N)]
    def sc(j,i):
        s=0
        for f,k in zip(SW[j],PK[i]):
            if f and k and k not in JUNK: s+= 3 if f==k else -.5
            elif not f and k in JUNK: s+=.3
            elif f and k in JUNK: s-=.1
            elif k: s-=.3
        return s
    Bd=abs(M-N)+330 if M>500 else max(M,N)
    prev=np.full(N+1,-1e9); prev[0]=0
    for i in range(1,N+1): prev[i]=prev[i-1]-.4
    TR=np.zeros((M+1,N+1),np.int8); TR[0,1:]=2
    for j in range(1,M+1):
        cur=np.full(N+1,-1e9); cur[0]=prev[0]-.4; TR[j,0]=3
        for i in range(max(1,j-Bd),min(N,j+Bd)+1):
            a=prev[i-1]+sc(j-1,i-1); b=cur[i-1]-.4-(.4 if TR[j,i-1]!=2 else 0); d=prev[i]-.4-(.4 if TR[j-1,i]!=3 else 0)
            if a>=b and a>=d: cur[i]=a;TR[j,i]=1
            elif b>=d: cur[i]=b;TR[j,i]=2
            else: cur[i]=d;TR[j,i]=3
        prev=cur
    i,j=N,M; al={}
    while i>0 and j>0:
        t=TR[j,i]
        if t==1: al[j-1]=i-1;i-=1;j-=1
        elif t==2:i-=1
        else:j-=1
    n1=n2=0
    for c,b in pair.items():
        for j,r in sorted(cols[c].items()):
            f=key(fe(r)[0])
            if j not in al: continue
            v=pc[b].get(al[j]); k=key(v)
            if not re.search('[A-Za-z]{2}',n(v or '')) or k in JUNK or re.search('[ぁ-ん一-龥]',v): continue
            n1+=1
            if f!=k: n2+=1; out.append((r[0],g,e,j,c,e4,al[j],b,n(r[11]),n(fe(r)[0]),v,str(r[13])))
    print(g[9:] or 'I',e,'->',e4,'rows',M,N,'compared',n1,'differ',n2,flush=True)
pickle.dump(out,open('alldiff.pkl','wb'))
