import sys; sys.path.insert(0,'/tmp/w/sub')
from enc import *
out={}; rest=[]
ORDER['TT-20103']={'D0':1,'41':0}; ORDER['TT-19249']={'41':0,'61':1,'%s0':1}; PSEUDO={'TT-19249':'%s%s'}
CTRL='TT-21820 TT-21821 TT-21826 TT-21831 TT-21832 TT-21834 TT-21835 TT-21838 TT-23224 TT-23744 TT-24107 TT-24503'.split()
for t in CTRL: ORDER[t]={'41':16}
for tt,en in L:
    g,e,row,jp,_=T[tt]
    jp=PSEUDO.get(tt,jp)
    if not jp_args(jp) and tt not in CTRL and not (g=='DQ Heroes II' and e in('36','42')): rest.append(tt); continue
    m,p=encode(en,jp,ORDER.get(tt),g=='DQ Heroes II')
    if p: print('left as is',tt,p); continue
    out[tt]=[en,ORDER.get(tt,{})]+([PSEUDO[tt]] if tt in PSEUDO else [])
json.dump(out,open(R+'translation/ps4_name_messages_v123.json','w',encoding='utf-8'),ensure_ascii=False,indent=0); print(len(out))

print(len(rest),[(t,T[t][1],T[t][2]) for t in rest])
