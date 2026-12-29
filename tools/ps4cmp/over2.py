import sys,os,pickle,collections; sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); sys.dont_write_bytecode=True
import textbuild as t; from textbuild import wrap,width
A=pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb')); g=t.GAME['/dqh1/']; O=[]
c=collections.Counter()
for r in A:
    tt,pre,e,tno,ri,ci,kind,j,sw,cap,top,bw,mu,ml,si=r
    if pre!='/dqh1/' or kind!='wrap' or cap is None or cap==99: continue
    n=sw.count('\n')+1
    if n>cap:
        lim=top
        while wrap(si,g,lim).count('\n')+1>cap and lim<3000: lim+=4
        O.append((lim,tt,e,ri,ci,cap,n,round(top),bw,si))
        c[(e,ci,cap,n)]+=1
print(len(O),c); L=sorted(x[0] for x in O); print('width needed',L[0],L[len(L)//2],L[-10:]); print(collections.Counter((x[2],x[4],x[7],x[8]) for x in O).most_common(5))
for x in sorted(O)[-6:]+[x for x in O if x[2]==3][:20]: print(x[:9],x[9][:90])
pickle.dump(O,open('/tmp/w/sub/over2.pkl','wb'))
