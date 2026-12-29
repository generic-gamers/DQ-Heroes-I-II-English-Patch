from gen import *
for g,e in (('DQ Heroes','101'),('DQ Heroes II','917')):
    S,P,K,F,carry,al,sk,own,ch,groups,T,prob=final(g,e)
    N=[ch.get(j,T[j]) for j in range(len(S))]; NF=[key(x or '') for x in N]; inv={a:j for j,a in al.items()}
    print('##',g,'rows',len(S),'changed',len(ch))
    # 1 every aligned PS4 line fully shown within +-3 rows
    miss=[]
    for i,k in enumerate(K):
        if k and i in inv:
            w='';p=None
            for x in range(max(0,inv[i]-3),min(len(S),inv[i]+5)):
                if NF[x]!=p:w+=NF[x]
                p=NF[x]
            if k not in w: miss.append((i,n(P[i]),S[inv[i]][0]))
    print('1 PS4 lines not shown (with a row):',miss)
    print('2 PS4 lines without a Switch row:',[(i,n(P[i])) for i in sk if K[i] and not any(K[i] in NF[x] for x in range(max(0,i-sk.index(i)-4),min(len(S),i-sk.index(i)+4)))])
    # 3 foreign wording: row text must be inside nearby cell text
    bad=[]
    for j in range(len(S)):
        if not NF[j]:
            if al[j] is not None and K[al[j]]: bad.append((S[j][0],'EMPTY',n(P[al[j]])))
            continue
        near=[K[x] for x in range(max(0,al[j]-2),min(len(K),al[j]+3))]+[K[carry[al[j]]]]
        if NF[j] not in ''.join(K[max(0,al[j]-3):al[j]+4]) : bad.append((S[j][0],n(N[j]),n(P[al[j]])))
    print('3 rows with other wording:',bad)
    # 4 order: sequence of deduped rows equals PS4 sequence
    seq='';p=None
    for x,f in enumerate(NF):
        if S[x][0] in NOPS4: continue
        if f!=p: seq+=f
        p=f
    want=''.join(k for i,k in enumerate(K) if i not in sk or i==1675)
    import difflib
    print('4 sequence equal:',seq==want,len(seq),len(want))
    if seq!=want:
        sm=difflib.SequenceMatcher(None,seq,want,autojunk=False) if len(seq)<3000 else None
        # chunk diff by row
        A=[f for x,f in enumerate(NF) if x==0 or f!=NF[x-1]]
    # exact characters
    big_=n('\n'.join(P)); bb=[S[j][0] for j in range(len(S)) if N[j] and S[j][0] not in NOPS4 and n(N[j]) not in big_]
    print('5 not char-exact PS4 text:',len(bb),[(b) for b in bb][:40])
    import re as _r
    W=lambda t:_r.findall(r"[A-Za-z0-9']+",bare(t or '').lower())
    a=[];p=None
    for j in range(len(S)):
        if S[j][0] in NOPS4: continue
        if NF[j]!=p: a+=[(w,S[j][0]) for w in W(N[j])]
        p=NF[j]
    b=[w for i,v in enumerate(P) if i not in sk or i==1675 for w in W(v)]
    sm=difflib.SequenceMatcher(None,[x[0] for x in a],b,autojunk=False)
    for t,i1,i2,j1,j2 in sm.get_opcodes():
        if t!='equal': print('  6',t,a[i1:i2][:1],' '.join(x[0] for x in a[i1:i2]),'|',' '.join(b[j1:j2]))
