import sys; sys.path[:0]=['/tmp/w','/tmp/w/ps4cmp']
from swtab import *
import collections,pickle
from itertools import groupby
def grp(R):
    o=collections.OrderedDict()
    for i,r in enumerate(R):
        if r[2]<50: o.setdefault((r[2],r[3]),[]).append(i)
    return o
if __name__=='__main__':
    from gen import final
    print('@')
    for g,G,e in(('I','DQ Heroes','101'),('II','DQ Heroes II','917')):
        S,P,K,F,carry,al,sk,own,ch,groups,T,prob=final(G,e); R=sw(g)[1]; E,ET,_=ps4en(g)
        a,b=grp(R[:len(S)]),grp(E)
        print('##',g,'groups same order',list(a)==list(b),'extra rows',sk)
        for k in b:
            d=len(b[k])-len(a.get(k,[])); s=[x for x in sk if x in b[k]]
            if d or s: print(k,'switch',len(a.get(k,[])),'ps4',len(b[k]),'diff',d,'my extras',s,'OK' if d==len(s) else '<<<<')
        # check index alignment inside group
        bad=[(j,al[j]) for j in al if R[j][2:4]!=E[al[j]][2:4]]; print('rows whose movie/flag differ',len(bad),bad[:10])
