"""PS4 English display times for every Switch subtitle row -> translation/ps4_subtitle_times_en_v123.json"""
import sys; sys.path[:0]=['/tmp/w','/tmp/w/ps4cmp']
from win import *
out={}
for g,pre in(('I','/dqh1/'),('II','/dqh2/')):
    S,P,R,E,cur,al,sk=state(g); rows={}; _ev=json.load(open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/ps4_subtitle_events_v123.json'))[pre]; EVP={e['ps4'] for e in _ev if not e.get('variant')}; EVA={e['ps4'] for e in _ev}
    FIX={229:233,1661:1676} if g=='I' else {182:189,183:190,1405:1428,1863:1890}
    for j,x in al.items():
        s,e=E[x][:2]; kind='line' if key(P[x]) else 'empty'
        i=int(S[j][7])
        if i in FIX: x=FIX[i]; s,e=E[x][:2]; kind='line'
        elif x in EVP or x in FIX.values(): print('@ row',i,'was',x,n(P[x])); s,e,kind=-1,-1,'empty'
        rows[i]=[x,s,e,kind]
    esc=lambda t:t.replace('\x1b','\\e')
    text={str(x):esc(P[x]) for x in sorted({r[0] for r in rows.values()}|EVP) if P[x]}
    out[pre]=dict(text=text,rows={str(k):rows[k] for k in sorted(rows)},lines={str(x):list(E[x][:2]) for x in range(len(E)) if x in EVA})
json.dump(out,open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/ps4_subtitle_times_en_v123.json','w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False)
print('@',{p:(len(v['rows']),len(v['lines'])) for p,v in out.items()})
