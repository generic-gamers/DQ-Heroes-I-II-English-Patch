import pickle,collections,os,sys
import textbuild
H,ROWS=textbuild.load_tt(); byid={r[0]:r for r in ROWS}
W=os.environ['DQH_WORK']
L=pickle.load(open(W+'/build/text_log.pkl','rb'))
over=0;tot=0
for l in L:
    if l[0]=='FILL': continue
    r=byid.get(l[0])
    if not r: continue
    if (l[1]=='/dqh2/' and l[2]==917) or (l[1]=='/dqh1/' and l[2]==101): continue
    jl=(r[11] or '').count('\n')+1; el=l[6].count('\n')+1
    cap=max(jl,3) if jl>=2 else jl
    tot+=1; over+= el>cap
print(sys.argv[1],'over',over,'of',tot)
