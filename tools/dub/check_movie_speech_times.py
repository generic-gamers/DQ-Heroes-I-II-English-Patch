import sys; sys.path[:0]=['/tmp/w','/tmp/w/ps4cmp','/tmp/w/sub']; sys.argv=['x','1']
src=open('/tmp/w/sub/sim.py').read().split("for b in(1,0):")[0]; exec(src)
U=pickle.load(open('/tmp/w/trial_new/build/text_entries.pkl','rb')); D=dict(U); D.update(pickle.load(open('/tmp/w/trial_new/build/dub_subtitle_entries.pkl','rb')))
def tl(X,pre,m,hero=0):
    G=SE.GAMES[pre]; T=[r[0] for r in raw.tabs(X[(pre,G['text'])])[0]['rows']]; R=SE.recs(X[(pre,G['timing'])],pre); return play(pre,T,R,m,hero)

for pre in('/dqh1/','/dqh2/'):
    for m in range(0,8):
        try: a,b=tl(U,pre,m),tl(D,pre,m)
        except ValueError: continue
        print('==',pre,m,'undub',len(a),'dub',len(b))
        for i in range(min(16,len(b))): print('  U',a[i][:2] if i<len(a) else '',' D',b[i][0],b[i][1],b[i][2][:64])
