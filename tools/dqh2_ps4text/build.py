import sys,os
mode=sys.argv[1]; os.environ['DQH_PS4BREAKS']=mode
exec(open('/tmp/w/db/rebuild.py').read().split("if __name__=='__main__'")[0])
import assemble_text as A, pickle
S=pickle.load(open('/tmp/w/db/shipped_text.pkl','rb')); OUT={}
for e in A.C['/dqh2/']:
    nb,ch=A.build_entry('/dqh2/',e); OUT[e]=nb
pickle.dump((OUT,A.LOG,A.PROB,A.AUD),open(f'/tmp/w/db/out{mode}.pkl','wb'))
print('mode',mode,'strings',len(A.LOG),'problems',len(A.PROB))
dif=[]; tot=0
for e in OUT:
    for x,(a,b) in enumerate(zip(tabs(S[e]),tabs(OUT[e]))):
        if isinstance(a,bytes): assert a==b; continue
        for ri,(p,q) in enumerate(zip(a['rows'],b['rows'])):
            for ci,(u,v) in enumerate(zip(p,q)):
                tot+=1
                if u!=v: dif.append((e,x,ri,ci,u,v))
print('cells',tot,'different from v1.22',len(dif))
n=lambda b: b' '.join(b.replace(b'\r\n',b' ').replace(b'\n',b' ').split())
real=[d for d in dif if n(d[4])!=n(d[5])]
print('only breaks/padding',len(dif)-len(real),'wording',len(real)); pickle.dump((dif,real),open(f'/tmp/w/db/dif{mode}.pkl','wb'))
for d in real[:12]: print(d[:4],n(d[4])[:110],b'->',n(d[5])[:110])
