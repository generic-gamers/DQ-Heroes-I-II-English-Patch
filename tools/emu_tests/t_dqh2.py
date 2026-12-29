import run_builder2 as R, harness, random, pickle, sys
harness.IMG='/home/claude/w/emu/main_v110.bin'
L=pickle.load(open('/tmp/claude-0/-home-claude/0f08893e-56ff-5a06-b804-b97de7885071/scratchpad/rt/work/build/text_log.pkl','rb'))
S=[r[6] for r in L if r[1]=='/dqh2/' and r[0]!='FILL' and len(r[6])>8]
random.seed(1); random.shuffle(S); S=S[:int(sys.argv[1])]
def flat(t): return t.replace('\\e','\x1b').replace('\n',' ') if False else t.replace('\n',' ')
stat={False:[0,0,0,0],True:[0,0,0,0]}  # n, err, midword breaks, overwide lines
for s in S:
    t=s.replace('\n',' ')
    if not t.isascii() or '\\e' in t: continue
    w=random.choice([260.0,380.0,500.0]); 
    for p in (False,True):
        r=R.run(t,w,patched=False,revert=not p)
        st=stat[p]; st[0]+=1
        if r[0]=='ERR': st[1]+=1; continue
        brk,T=r
        mids=[b for b in brk if isinstance(b,tuple)]; st[2]+=len(mids)
        cuts=sorted([b[1] if isinstance(b,tuple) else b for b in brk])
        pos=[0]+cuts+[len(t)]
        for a,b in zip(pos,pos[1:]):
            line=t[a:b].rstrip(' ')
            wd=sum((12.0 if c==' ' else T[ord(c)-32])*2.0 for c in line)
            if wd>w and ' ' in line.strip(): st[3]+=1
print('orig  [n,err,midword,overwide]',stat[False]); print('patch [n,err,midword,overwide]',stat[True])
