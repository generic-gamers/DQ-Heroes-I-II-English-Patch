from gen import *
import json
R='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/'
print('@')
O={r[0]:r for r in OLD}; NEW={r[0]:r for r in ROWS}
pin={}; why={}
def put(i,t,w): pin[i]=[t,False]; why[i]=w
# 1 formerly shortened / changed official lines: value must not depend on which table is loaded
odd=[]
for i in NEW:
    if i in O and i not in ns['RAGNAR118']:
        a,b=fe(O[i]),fe(NEW[i])
        if n(a[0])!=n(b[0]) or a[1]!=b[1] and a[0]!=b[0]:
            if O[i][1] in PS and a[0] and n(a[0]) in big[O[i][1]]: put(i,a[0],'pinned')
            else: odd.append((i,n(a[0])[:90],n(b[0])[:90]))
print('pinned',len(pin),'table differences not PS4 text:',odd)
# 2 subtitles
for g,e in (('DQ Heroes','101'),('DQ Heroes II','917')):
    S,P,K,F,carry,al,sk,own,ch,groups,T,prob=final(g,e)
    for j,t in ch.items(): put(S[j][0],t,'subtitle')
# 3 other tables, by exact PS4 cell
def c(g,e,row,col):
    v=PS[g][(e,'0',row,col)]; assert v; return v
B='DQ Heroes II'
for i,a in {'TT-15738':('26',529,'C3'),'TT-18739':('131',66,'C1'),'TT-21422':('151',1145,'C1'),'TT-21440':('151',1163,'C1'),
 'TT-21775':('156',203,'C1'),'TT-21783':('156',211,'C1'),'TT-21872':('161',57,'C1'),'TT-21876':('161',61,'C1'),
 'TT-25534':('176',3473,'C1'),'TT-25535':('176',3474,'C1'),'TT-25539':('176',3478,'C1'),'TT-25540':('176',3479,'C1'),
 'TT-26376':('191',150,'C2'),'TT-26416':('191',173,'C2'),
 'TT-26725':('201',120,'C1'),'TT-26726':('201',121,'C1'),'TT-26727':('201',122,'C1'),'TT-26728':('201',123,'C1'),'TT-26729':('201',124,'C1')}.items(): put(i,c(B,*a),'table')
# same Japanese sentence has an official PS4 line elsewhere
import unicodedata
def jk(t): return re.sub(r'[\s\u3000]+','',unicodedata.normalize('NFKC',t or ''))
b=set(bad(OLD))
for i in ('TT-16443','TT-16451','TT-16461','TT-16471','TT-16499','TT-24141'):
    s=[r for r in OLD if r[1] in PS and r[0] not in b and jk(r[11])==jk(O[i][11]) and fe(r)[0]]
    print(i,[(r[0],r[1],r[5],r[7],n(fe(r)[0])) for r in s]); put(i,fe(s[0])[0],'same Japanese')
for i in ('TT-19748','TT-19749'): put(i,O[i][12],'pinned')
pin['TT-26731']=['Put yer back intae it!',True]; why['TT-26731']='Switch-only line that wrongly carried another phrase\'s PS4 text'
print(collections.Counter(why.values()))
json.dump(pin,open(R+'translation/ps4_exact_v123.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
pickle.dump((pin,why,{i:fe(O[i])[0] for i in pin}),open('pin.pkl','wb'))
for i in why:
    if why[i] in('table','same Japanese') or i=='TT-26731': print(i,'|',n(O[i][11])[:70],'|',n(fe(O[i])[0])[:100],'->',n(pin[i][0])[:150])
