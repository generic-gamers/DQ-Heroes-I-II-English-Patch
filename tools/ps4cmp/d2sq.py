from d2bal import *
A=[r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb')) if r[1]=='/dqh2/' and r[2]==37 and isinstance(r[8],str) and r[8][:1]!='\x02']
O=[]; P=0
for r in A:
    n,l=lines(r[8],688.,114.,(60.,24.),2,6.); s=e.rf(OBJ+0x7c)
    n2,l2=lines(r[8],772.,126.,(60.,16.),3,2.); s2=e.rf(OBJ+0x7c)
    if s<29.99: O.append((round(s/30*100),r[0],l2,round(s2/30*100),r[8]))
    P+= s2<29.99
O.sort(); print('letters narrowed on Switch:',len(O),'of',len(A),'| in the PS4 box:',P); print(collections.Counter(o[0]//5*5 for o in O),'needs 3 lines on PS4:',sum(o[2]==3 for o in O))
for o in O[:12]: print(o)
for o in O:
    if o[1] in('TT-20330','TT-20340','TT-20335','TT-20332'): print('seen in game:',o)
lines("Fer the love o'\\eMV How many o' these villains are there!? We're in a quare auld pickle here, so we are...",688.,114.,(60.,24.),2,6.); print('TT-20340 scale',e.rf(OBJ+0x7c))
