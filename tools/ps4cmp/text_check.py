from sub import *
import pickle,json,os
print('@')
T='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/'
s=open(T+'assemble_text.py').read(); s=s[s.index('OVR={}'):s.index('IDX=collections')]
ns2=dict(os=os,re=re,json=json,collections=collections,TRANSLATION='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation'); exec(s,ns2); f=ns2['final_english']
O={r[0]:r for r in OLD}; N={r[0]:r for r in ROWS}
d=[i for i in N if i in O and n(f(O[i])[0])!=n(f(N[i])[0])]; print('final text differs between the two tables:',len(d),d[:10])
raw=[i for i in N if i in O and f(O[i])[0]!=f(N[i])[0]]; print(' differs in raw notation only:',len(raw),[(i,f(O[i])[0][:60],f(N[i])[0][:60]) for i in raw[:4]])
pin,why,was=pickle.load(open('pin.pkl','rb'))
# format
same=0;diff=[]
rawps={g:'\n'.join(v for v in PS[g].values()) for g in PS}
for i,(t,rd) in pin.items():
    if i=='TT-26731': continue
    if t in rawps[O[i][1]] or t in rawps['DQ Heroes']: same+=1
    else: diff.append((i,t[:80]))
print('raw-exact in PS4 files:',same,'not:',diff)
chg=[i for i in O if i in N and n(f(O[i])[0])!=n(fe(O[i])[0])] 
