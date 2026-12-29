import sys,re,random,collections
sys.argv=[sys.argv[0]]+sys.argv[1:]; ARGS=sys.argv[1:]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/tmp/w/tl.py').read().split("for pre in(")[0])
from pocketsphinx import Decoder
d=Decoder(samprate=16000)
W=lambda t:re.sub(r"[^a-z' ]+",' ',re.sub(r'\x1b(F.|M.|C.|R)',' ',t).lower()).split()
SH=[-4,-2,0,2,4]
for a in ARGS:
    g,m,f=a.split(':'); x=tl(D,'/'+g+'/',int(m)); raw_=open(f'/tmp/w/dub/{f}.raw','rb').read(); hit=tot=ctl=0; ex=[]
    L=[W(r[2].decode()) for r in x]
    for i,r in enumerate(x):
        if len(L[i])<3: continue
        s=raw_[int((r[0]/60-0.15)*16000)*2:int((r[1]/60+0.25)*16000)*2]
        d.start_utt(); d.process_raw(s,full_utt=True); d.end_utt(); h=(d.hyp().hypstr if d.hyp() else '').split()
        k=sum(w in h for w in set(L[i])); o=random.choice([q for q in L if q is not L[i]]); hit+=k; tot+=len(set(L[i])); ctl+=sum(w in h for w in set(o))/max(1,len(set(o)))*len(set(L[i])); ex.append((r[0]/60,' '.join(L[i])[:60],' '.join(h)[:70]))
    res={}
    for sh in SH:
        q=0
        for i,r in enumerate(x):
            if len(L[i])<3: continue
            p0=max(0,r[0]/60-0.1+sh); z=raw_[int(p0*16000)*2:int((r[1]/60+0.1+sh)*16000)*2]
            if len(z)<8000: continue
            d.start_utt(); d.process_raw(z,full_utt=True); d.end_utt(); h=(d.hyp().hypstr if d.hyp() else '').split(); q+=sum(w in h for w in set(L[i]))
        res[sh]=q
    print('   words found when the subtitle windows are shifted by seconds:',res)
    print(a,'lines',len(ex),'words of the subtitle recognised %d of %d (%.0f%%), control with another line %.0f%%'%(hit,tot,100*hit/tot,100*ctl/tot)); [print('   %.1f'%e[0],e[1],'|',e[2]) for e in ex[:4]]
