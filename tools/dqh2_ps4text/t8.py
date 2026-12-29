# every string changed by the PS4-breaks data, through the real wrap code at the dialogue and description sizes
import pickle,re,sys,time
src=open('t4.py').read().split('random.seed(1)')[0]; exec(src)
d,_=pickle.load(open('/tmp/w/db/dif1.pkl','rb')); t0=time.time(); st={}
for (W,L) in ((960,3),(960,2),(660,0),(450,4),(376,2)):
    n=bad=flow=0; mr=1
    for x in d:
        s=x[5].decode().replace('\r\n','\n')
        if not s: continue
        o=fit(s,W,L); 
        if not o: bad+=1; continue
        out,r=o; n+=1; mr=min(mr,r)
        if re.sub(r'\s','',out)!=re.sub(r'\s','',s) or len(out)!=len(s): bad+=1; print('changed',x[:4])
        if out!=s: flow+=1
        if r>0.21 and L and out.count('\n')+1>L: bad+=1
        for l in (out.split('\n') if out!=s or r<1 else []):
            if ' ' in l.strip() and width(l.rstrip())*r>W+1.6: bad+=1; print('wide',x[:4],W,repr(l)[:80])
    print('width',W,'lines',L,'| strings',n,'wrapped',flow,'problems',bad,'narrowest letters %.2f'%mr,'%.0fs'%(time.time()-t0),flush=True)
