from full2 import *
O={r[0]:r for r in OLD}
def table(g,e): 
    return sorted([r for r in OLD if r[1]==g and str(r[5])==e],key=lambda r:int(r[7]))
def key(t): return re.sub(r'[^a-z0-9]+','',bare(t).lower())
CFG=(('DQ Heroes','101',None),('DQ Heroes II','917','398'))
def ps4lines(g,e4):
    d=[(k[2],v) for k,v in PS[g].items() if k[0]==e4]; d.sort(key=lambda x:int(x[0])); return d
if __name__=='__main__':
    for g,e,e4 in CFG:
        S=table(g,e); e4=e4 or collections.Counter(str(r[9]) for r in S).most_common(1)[0][0]
        P=ps4lines(g,e4); F=[key(fe(r)[0] or '') for r in S]
        big_=''; prev=None
        for f in F:
            if f!=prev: big_+=f
            prev=f
        un=[(i,v) for i,v in P if key(v) and key(v) not in big_]
        print('##',g,'PS4 entry',e4,'lines',len(P),'switch rows',len(S),'PS4 lines not shown:',len(un))
        own=[r for r in S if fe(r)[0] and key(fe(r)[0]) not in ''.join(key(v) for i,v in P)]
        print('own rows',len(own))
        pickle.dump((e4,un,[r[0] for r in own]),open(f'sub_{e}.pkl','wb'))
        for i,v in un: print(i,n(v))
