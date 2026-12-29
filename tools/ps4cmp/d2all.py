from d2run import *
A=[r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb')) if r[1]=='/dqh2/' and r[2]==37 and r[8]]
nm=[r for r in A if not isinstance(r[8],str) or r[8][:1]=='\x02']; T=[r for r in A if r not in nm]
C=collections.Counter(); bad=[]; mr=mb=0; words=lambda s:re.sub(r'\s+','',s)
import re
def vis(D,cl): return {y:v for y,v in rows(D).items() if cl[1]-1<=y+4 and v[0][3]-6<=cl[1]+cl[3]}
def plain(t): return re.sub(r'\\e(M[UVP]|S\d|R|.)','',t)
mode=sys.argv[1]
if mode=='one':
    for r in T:
        mu.mem_write(BAL+8,struct.pack('<i',0)); opn(r[8]); 
        tot,l=struct.unpack('<ii',mu.mem_read(BOX+0x74,8)); mu.mem_write(BOX+0x4e0,struct.pack('<i',tot)); C[l]+=1
        D,cl=draw(); R=rows(D); V=vis(D,cl); right=max(x[2] for v in R.values() for x in v); bot=max(v[0][3] for v in R.values()); mr=max(mr,right); mb=max(mb,bot)
        n=sum(len(v) for v in R.values()); 
        w=min(x[2]-x[0] for v in R.values() for x in v); got=''.join(x[1] for y in sorted(R) for x in R[y])
        pr=[]
        if len(V)!=l or len(R)!=l: pr.append('lines')
        if right>192+772-60+16: pr.append('right %.0f'%right)
        if bot>238: pr.append('bottom')
        if e.rf(BOX+0x7c)<29.99: pr.append('narrow')
        if '\\e' not in r[8] and words(got).replace('#','')!=''.join(ch for ch in words(r[8]) if 33<=ord(ch)<127): pr.append('text '+got[:60])
        if pr: bad.append((r[0],pr,r[8][:80]))
    print('texts',len(T),'name messages not run',len(nm),'lines',dict(C),'furthest right',round(mr),'lowest',round(mb),'problems',len(bad)); [print(b) for b in bad[:12]]
else:
    mu.mem_write(0x313c1044,struct.pack('<ii',20,10)); L={}
    P=[(a,b) for a,b in zip(T,T[1:])]; import random; random.seed(4); P=random.sample(P,int(sys.argv[2])); worst=0
    P+= [(r,r2) for r,r2 in zip([t for t in T if len(t[8])>108][:15],[t for t in T if len(t[8])>108][15:30])]
    for a_,b_ in P:
        mu.mem_write(BAL+8,struct.pack('<i',0)); opn(a_[8]); la=struct.unpack('<i',mu.mem_read(BOX+0x78,4))[0]
        for i in range(260): frame()
        D,cl=draw(); assert len(vis(D,cl))==la,(a_[0],'first')
        mu.mem_write(BAL+8,struct.pack('<i',2)); opn(b_[8]); tot,lb=struct.unpack('<ii',mu.mem_read(BOX+0x74,8)); seen=set(); done=None
        for i in range(420):
            frame()
            if i%6==0:
                D,cl=draw(); V=vis(D,cl); seen|={''.join(x[1] for x in v) for v in V.values()}
        full=[''.join(x[1] for x in v) for y,v in sorted(rows(D).items())][-lb:]; fin=[''.join(x[1] for x in v) for y,v in sorted(vis(D,cl).items())]
        shown=struct.unpack('<i',mu.mem_read(BOX+0x4e0,4))[0]; C[(la,lb)]+=1
        if shown!=tot or fin[-lb:]!=full: bad.append((a_[0],b_[0],la,lb,shown,tot,fin,full))
    print('pairs',len(P),'by lines',dict(C),'problems',len(bad)); [print(b) for b in bad[:6]]
