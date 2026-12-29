import sys,pickle,json; sys.path[:0]=['/tmp/w','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools']
sys.dont_write_bytecode=True
from subload import *; import subtitle_events as SE
C=pickle.load(open('/tmp/w/trial_old/cache/entries.pkl','rb')); EV=json.load(open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/ps4_subtitle_events_v123.json'))
def play(pre,T,R,mv,hero,rate=2):
    # list building: row skipped if hero flag is the other one; DQH1 max 128, DQH2 max 200
    L=[i for i,r in enumerate(R) if r[2]==mv and r[3]!=(1-hero)]; assert len(L)<=(128 if pre=='/dqh1/' else 200),(mv,len(L))
    end=max(R[i][1] for i in L)+30; p=0; seen=set(); out=[]; dt=float(rate)
    for t in range(0,end,rate):
        hit=None
        for k in range(p if pre=='/dqh1/' else 0,len(L)):
            s,e=R[L[k]][:2]
            if (s-dt<t and e>=t) or (s>=t and t+dt>e) or (pre=='/dqh2/' and t+dt<=s and k in seen): hit=k;break
        if hit is not None:
            if pre=='/dqh1/': p=hit
            seen.add(hit); x=T[L[hit]]
        else: x=None
        if not out or out[-1][2]!=x: out.append([t,t,x])
        out[-1][1]=t
    return [o for o in out if o[2]]
for b in(1,):
    te=pickle.load(open(f'/tmp/w/sub/te_{b}.pkl','rb'))
    for pre in('/dqh1/','/dqh2/'):
        G=SE.GAMES[pre]; T=[r[0] for r in raw.tabs(te[(pre,G['text'])])[0]['rows']]; R=SE.recs(te[(pre,G['timing'])],pre); R0=SE.recs(C[pre][G['timing']],pre)
        assert len(te[(pre,G['timing'])])==len(C[pre][G['timing']])
        import collections
        print('##',pre,'linebreak mode',b,'rows',len(R),'rows per movie changed',{m:(sum(r[2]==m for r in R0),sum(r[2]==m for r in R)) for m in set(r[2] for r in R0) if sum(r[2]==m for r in R0)!=sum(r[2]==m for r in R)})
        ok=0
        for ev in EV[pre]:
            for hero in(0,1):
                tl=play(pre,T,R,ev['movie'],hero); key=lambda x:re.sub(rb'[^A-Za-z]+',b'',x)
                txt=key(re.sub(r'\\e(F.|M.)','',ev['text']).encode()); h=[o for o in tl if key(o[2])==txt]
                exp=ev['flag'] in(255,hero)
                good=bool(h)==exp and (not exp or any(abs(o[0]-ev['start'])<=4 and o[1]>=ev['end']-4 for o in h))
                ok+=good
                if not good: print('  BAD',ev['ps4'],hero,exp,h[:3],ev['start'],ev['end'])
        print('  new lines shown at the right time and only for the right hero:',ok,'of',2*len(EV[pre]))
        # every movie: all rows appear, in order
        lost=[]
        for m in sorted({r[2] for r in R if r[2]<50}):
            for hero in(0,1):
                L=[i for i,r in enumerate(R) if r[2]==m and r[3]!=(1-hero) and r[1]>r[0]]; tl=[o[2] for o in play(pre,T,R,m,hero)]
                w=[T[i] for i in L if T[i]]; w=[x for k,x in enumerate(w) if k==0 or x!=w[k-1]]; g=[x for k,x in enumerate(tl) if k==0 or x!=tl[k-1]]
                if w!=g: lost.append((m,hero,[x for x in w if x not in g][:3],len(w),len(g)))
        print('  movies where a line is lost or out of order:',lost)
        # what changed in shown time compared with the original timing
        same=collections.Counter(tuple(r) for r in R)&collections.Counter(tuple(r) for r in R0); print('  timing records unchanged',sum(same.values()),'of',len(R))
