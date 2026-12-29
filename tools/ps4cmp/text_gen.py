from plan import *
MAN={ # blank cell comes BEFORE the PS4 line it belongs to -> split official line
 'TT-14048':(773,0,'and help bring him back'),'TT-14049':(773,1,'as well...?'),
 'TT-29245':(1091,0,'The upper hand is ours!'),'TT-29246':(1091,1,'Onwards to victory!'),
 'TT-14047':(771,1,'might yet be spared...'),'TT-14223':(949,1,'to come and sweep me off my feet!'),'TT-14224':(949,1,'to come and sweep me off my feet!')}
NOPS4={'TT-14322','TT-14525','TT-14827','TT-14998','TT-13524'}
def final(g,e):
    S,P,K,F,carry,al,sk,own,new,note,prob=plan(g,e); M=len(S); T=[fe(r)[0] for r in S]; ch={}
    touched=set(new)|set(note)|prob
    groups=[];
    for j in range(M):
        if K[al[j]] or not groups: groups.append([j])
        else: groups[-1].append(j)
    def good(G):
        c=K[al[G[0]]]; fs=[F[j] for j in G]; fs=[f for x,f in enumerate(fs) if x==0 or f!=fs[x-1]]
        return ''.join(fs)==c
    # rows touched pull whole group; a group partly fed by a neighbour is re-laid too
    T2=set(); FORCE={'TT-30141','TT-14017','TT-14681','TT-14218','TT-29731','TT-29732'}
    for G in groups:
        if any(S[j][0] in FORCE for j in G) or (any(j in touched for j in G) and not good(G) and not good([j for j in G if S[j][0] not in NOPS4])): T2|=set(G)
    for G in groups:
        if not any(j in T2 for j in G): continue
        for x,j in enumerate(G):
            i=S[j][0]
            if i in MAN or i in NOPS4: continue
            ch[j]=P[al[G[0]]]
    # trailing blank own rows after a properly split group: repeat last piece
    for j,r in enumerate(S):
        if r[0] in MAN: ch[j]=MAN[r[0]][2]
    ch={j:t for j,t in ch.items() if n(t)!=n(T[j])}
    return S,P,K,F,carry,al,sk,own,ch,groups,T,prob
if __name__=='__main__':
    for g,e in (('DQ Heroes','101'),('DQ Heroes II','917')):
        S,P,K,F,carry,al,sk,own,ch,groups,T,prob=final(g,e)
        N=[ch.get(j,T[j]) for j in range(len(S))]; NF=[key(x or '') for x in N]
        print('##',g,'changed',len(ch))
        # leftover groups not equal to cell
        for G in groups:
            c=K[al[G[0]]]; fs=[NF[j] for j in G]; fs=[f for x,f in enumerate(fs) if x==0 or f!=fs[x-1]]
            if ''.join(fs)!=c:
                print('G P%d [%s]'%(al[G[0]],n(P[al[G[0]]]))); 
                for j in G: print('    ',S[j][0],'O' if S[j][0] in own else ' ','CH' if j in ch else '  ',n(N[j]))
