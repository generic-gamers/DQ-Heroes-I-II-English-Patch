src=open('/tmp/w/sub/sim.py').read().split("for b in(1,0):")[0]; exec(src)

print('@'); import collections
U=pickle.load(open('/tmp/w/trial_new/build/text_entries.pkl','rb')); D=pickle.load(open('/tmp/w/trial_new/build/dub_subtitle_entries.pkl','rb'))
EN=json.load(open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/ps4_subtitle_times_en_v123.json'))
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools')
norm=lambda b:re.sub(rb'[^A-Za-z]+',b'',re.sub(rb'\x1b(F.|M.|C.|R)',b'',b))
for g,pre in(('I','/dqh1/'),('II','/dqh2/')):
    G=SE.GAMES[pre]; T=[r[0] for r in raw.tabs(D[(pre,G['text'])])[0]['rows']]; R=SE.recs(D[(pre,G['timing'])],pre); E,P,_=ps4en(g)
    TU=[r[0] for r in raw.tabs(U[(pre,G['text'])])[0]['rows']]; mx=lambda t:(max(len(x) for x in t),max(x.count(b'\n') for x in t))
    print(pre,'longest text/line breaks: undub',mx(TU),'dub',mx(T),max(T,key=len))
    PT=[re.sub(rb'\x1b(F.|M.|C.|R)',b'',p.encode()) for p in P]
    n=bad=0; late=[]
    for m in sorted({r[2] for r in E if r[2]<50}):
        for hero in(0,1):
            if not any(r[2]==m and r[3]!=1-hero for r in R): continue
            tl=play(pre,T,R,m,hero)
            for x,e in enumerate(E):
                if e[2]!=m or e[3]==1-hero or e[1]<=e[0] or not norm(PT[x]): continue
                n+=1; h=[o for o in tl if norm(o[2])==norm(PT[x]) and o[0]<=e[1] and o[1]>=e[0]]
                if not h or abs(h[0][0]-e[0])>4 or h[0][1]<e[1]-6: bad+=1; late.append((m,hero,x,PT[x][:40],tuple(e[:2]),[o[:2] for o in h][:2]))
    print('  PS4 English lines checked',n,'not shown at the PS4 time',bad); [print('   ',l) for l in late[:14]]
print('== PS4 table played through the same logic, compared with the Dub table')
for g,pre in(('I','/dqh1/'),('II','/dqh2/')):
    G=SE.GAMES[pre]; T=[norm(r[0]) for r in raw.tabs(D[(pre,G['text'])])[0]['rows']]; R=SE.recs(D[(pre,G['timing'])],pre); E,P,_=ps4en(g)
    PT=[norm(p.encode()) for p in P]; n=d=0
    for m in sorted({r[2] for r in E if r[2]<50}):
        for hero in(0,1):
            if not any(r[2]==m and r[3]!=1-hero for r in E): continue
            a=[tuple(x) for x in play(pre,T,R,m,hero)]; VT=[norm(re.sub(r'\x1bE0..(.*?)\x1bE3..(.*?)\x1bE4..',lambda q:q.group(1+hero),p).replace('ï','i').encode()) for p in P]; b=[tuple(x) for x in play(pre,VT,E,m,hero)]; n+=len(b)
            for x in sorted(set(a)^set(b))[:4]: d+=1; print('  ',m,hero,'dub ' if x in a else 'PS4 ',x)
    print(pre,'displays on the PS4',n,'differences',d)
