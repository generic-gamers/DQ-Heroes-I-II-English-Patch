import pickle,re,struct,collections
d=open('pt/main_upd.bin','rb').read()
rec=pickle.load(open('base11a.pkl','rb')); tb=0x1043ed8
adv=[struct.unpack('<f',d[tb+4*i:tb+4*i+4])[0] for i in range(96)]
for a,b in rec:
    if tb<=a<tb+384:
        for k in range(0,len(b),4): adv[(a+k-tb)//4]=struct.unpack('<f',b[k:k+4])[0]
adv[0]=12.0
def w(s):
    s=re.sub('\x1b(R|..)',lambda m:'' if m.group(1)[0] in 'RC' else '@@',s.replace('\\e','\x1b'),flags=re.S)
    return sum(adv[ord(c)-32] if 32<=ord(c)<127 else 24 for c in s)
rows={r[0]:r for r in pickle.load(open('tt_rows.pkl','rb'))[1:]}
log=pickle.load(open('/mnt/attach/outputs/DQH_working_data/text_log.pkl','rb'))
def norm(s): return re.sub(r'\\e(F.|M.|R|C.|..)|[\s!?:.…]','',s)
res=collections.Counter(); ex=[]
S=[]
for l in log:
    if l[1]!='/dqh2/' or '\n' not in l[6]: continue
    r=rows.get(l[0]); 
    if not r: continue
    t=str(r[12] or ''); 
    if norm(t)!=norm(l[6]): res['text differs']+=1; continue
    # genuine breaks positions by count of normalised chars before
    def pos(s): 
        out=[];
        parts=s.split('\n')
        n=0
        for p in parts[:-1]: n+=len(norm(p)); out.append(n)
        return out
    S.append((l[0],l[2],l[6],set(pos(t))))
print(res,len(S),'with genuine',sum(1 for s in S if s[3]))
def classify(lines,tol,slack):
    W=[w(x.rstrip(' ')) for x in lines]; M=max(W); out=[]
    for i in range(len(lines)-1):
        nw=lines[i+1].lstrip(' ').split(' ')[0]
        out.append(W[i]+12+w(nw) > M*(1-tol)-slack)
    return out
for tol in (0,.05,.1,.15,.2,.25,.3,.35,.4,.5):
    c=collections.Counter()
    for id_,e,s,g in S:
        L=s.split('\n'); n=0
        for i,soft in enumerate(classify(L,tol,0)):
            n+=len(norm(L[i])); gen=n in g
            c[('gen' if gen else 'ours','soft' if soft else 'hard')]+=1
    print(tol,dict(c))
pickle.dump(S,open('softS.pkl','wb'))
