from extras import *
from gen import *
from gen import final
D={}
def load(g):
    G,e=(('DQ Heroes','101') if g=='I' else ('DQ Heroes II','917'))
    x=final(G,e); D[g]=(x,sw(g)[1],ps4en(g)[0]); return D[g]
def jp(r): return (r[11]or'').replace('\u3000',' ').replace('\n',' ')
if __name__=='__main__':
    print('@')
    (S,P,K,F,carry,al,sk,own,ch,groups,T,prob),R,E=load('I')
    inv={a:j for j,a in al.items()}
    def show(a,b):
        for i in range(a,b):
            j=inv.get(i); print(i,E[i][:4],n(P[i])[:62],'||',j,R[j][:4] if j is not None else 'EXTRA',jp(S[j])[:26] if j is not None else '')
        print('--')
    show(1040,1056); show(1322,1332); show(1674,1682); show(1755,1765); show(138,154)
