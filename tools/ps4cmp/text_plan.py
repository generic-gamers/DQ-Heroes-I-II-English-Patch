from align import *
def plan(g,e):
    S,P,K,F,carry,al,sk,own=align(g,e); M=len(S); inv={a:j for j,a in al.items()}
    cell=lambda j:K[al[j]]
    ok=[F[j]==cell(j) or (not cell(j) and F[j] and F[j] in K[carry[al[j]]]) for j in range(M)]
    def shown(i):   # PS4 line i locally shown?
        j=inv[i]; w=''; p=None
        for x in range(max(0,j-2),min(M,j+3)):
            if F[x]!=p: w+=F[x]
            p=F[x]
        return K[i] in w
    prob=set(j for j in range(M) if S[j][0] in own)
    prob|={inv[i] for i in range(len(P)) if K[i] and i in inv and not shown(i)}
    # rows with foreign text (not own by global test but text not in nearby cells)
    for j in range(M):
        if F[j] and not any(F[j] in K[x] or (K[x] and K[x] in F[j]) for x in range(max(0,al[j]-3),min(len(K),al[j]+4))): prob.add(j)
    new={}; note={}
    for j in sorted(prob):
        # grow over connected misplaced rows
        a=b=j
        while a>0 and not ok[a] and cell(a) or (a>0 and not cell(a) and not ok[a] and a!=j and 0): a-=1
        while b<M-1 and not ok[b+1]: b+=1
        # include row a only if needs full text
        for x in range(a,b+1):
            if cell(x):
                if F[x]!=cell(x): new[x]=P[al[x]]
        for x in range(a,min(M,b+2)):
            if not cell(x) and x not in new and (x in prob or (x>0 and x-1 in new) ): note[x]='BLANK'
    return S,P,K,F,carry,al,sk,own,new,note,prob
if __name__=='__main__':
    for g,e in (('DQ Heroes','101'),('DQ Heroes II','917')):
        S,P,K,F,carry,al,sk,own,new,note,prob=plan(g,e)
        print('##',g,len(prob),len(new),len(note)); keep=sorted(set(new)|set(note)|prob); out=set()
        for j in keep: out|={x for x in(j-1,j,j+1) if 0<=x<len(S)}
        p=None
        for j in sorted(out):
            if p is not None and j!=p+1: print('--')
            r=S[j]; jp=(r[11]or'').replace('\u3000',' ').replace('\n',' ')[:22]
            t='>> '+n(new[j]) if j in new else ('BLANK' if j in note else ('?? ' if j in prob else ''))
            print(r[0][3:],jp if j in keep else '','|',n(fe(r)[0]),'|',t,'' if j in new or K[al[j]] else '(P blank)'); p=j
