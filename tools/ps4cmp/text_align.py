from sub import *
import numpy as np
def align(g,e):
    e4,un,own=pickle.load(open(f'sub_{e}.pkl','rb')); S=table(g,e)
    d=dict((int(i),v) for i,v in ps4lines(g,e4)); N=max(d)+1; P=[d.get(i,'') for i in range(N)]
    K=[key(v) for v in P]; F=[key(fe(r)[0] or '') for r in S]
    M=len(S); carry=[0]*N; c=0
    for i in range(N):
        if K[i]: c=i
        carry[i]=c
    def sc(j,i):
        f=F[j]; k=K[i]
        if not f: return .5 if not k else 0
        if k: return 3 if f==k else 2 if f in k or k in f else -.6
        q=K[carry[i]]
        return 1.6 if f in q else -.2
    B=60; NEG=-1e9
    D=np.full((M+1,N+1),NEG); T=np.zeros((M+1,N+1),int); D[0,:4]=[0,-2,-4,-6]
    for j in range(M+1):
        for i in range(max(0,j-B),min(N,j+B)+1):
            if j and i and D[j-1,i-1]>NEG/2:
                v=D[j-1,i-1]+sc(j-1,i-1)
                if v>D[j,i]: D[j,i]=v;T[j,i]=1
            if i and D[j,i-1]-2.0>D[j,i]: D[j,i]=D[j,i-1]-2.0;T[j,i]=2
            if j and D[j-1,i]-500>D[j,i]: D[j,i]=D[j-1,i]-500;T[j,i]=3
    i=N;j=M;al={};sk=[]
    while j>0 or i>0:
        t=T[j,i]
        if t==1: al[j-1]=i-1;i-=1;j-=1
        elif t==2: sk.append(i-1);i-=1
        elif t==3: al[j-1]=None;j-=1
        else:
            if i>0 and j==0: sk.append(i-1); i-=1
            else: break
    return S,P,K,F,carry,al,sorted(sk),set(own)
if __name__=='__main__':
    for g,e in (('DQ Heroes','101'),('DQ Heroes II','917')):
        S,P,K,F,carry,al,sk,own=align(g,e)
        print('##',g,len(S),len(P),'skipped PS4 rows',[(i,n(P[i])[:60]) for i in sk],'switch rows w/o ps4',[S[j][0] for j in al if al[j] is None])
        bad=[]
        for j,r in enumerate(S):
            a=al[j]
            if a is None: continue
            q=K[a] or K[carry[a]]; f=F[j]
            ok = f==K[a] or (f and f in q)
            if not ok: bad.append((r[0],(r[11]or'').replace('\u3000',' ').replace('\n',' '),n(fe(r)[0]),a,n(P[a])))
        print('mismatch',len(bad))
        for b in bad: print(b)
