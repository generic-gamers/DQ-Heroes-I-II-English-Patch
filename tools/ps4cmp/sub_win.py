from extras import *
from gen import *
import json
PIN=json.load(open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/ps4_exact_v123.json'))
def state(g):
    G,e=(('DQ Heroes','101') if g=='I' else ('DQ Heroes II','917'))
    S,P,K,F,carry,al,sk,own,ch,groups,T,prob=final(G,e); R=sw(g)[1]; E=ps4en(g)[0]
    cur={}
    for j,r in enumerate(S): cur[int(r[7])]=(r[0],(ch.get(j,T[j]) or ''),r[11] or '')
    return S,P,R,E,cur,al,sk
if __name__=='__main__':
    print('@')
    for g in('I','II'):
        S,P,R,E,cur,al,sk=state(g)
        for x in sk:
            if not key(P[x]): continue
            s,t,m,f=E[x][:4]; print(f'#### {g} P{x} movie {m} flag {f} {s}-{t}  "{n(P[x])}"')
            for i in range(x-2,x+3):
                if 0<=i<len(E) and E[i][2]==m: print('   PS4',i,E[i][0],E[i][1],E[i][3],n(P[i])[:80])
            for i in sorted(cur):
                r=R[i]
                if r[2]==m and (r[3]==f or f==255 or r[3]==255) and r[1]>s-330 and r[0]<t+330: print('   SW ',i,cur[i][0],r[0],r[1],r[3],n(cur[i][1])[:80],'|',cur[i][2].replace('\u3000',' ').replace('\n',' ')[:30])
