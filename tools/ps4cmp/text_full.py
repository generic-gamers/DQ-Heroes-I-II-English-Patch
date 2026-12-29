from final import *; from raw import *
import csv
PS={'DQ Heroes':collections.OrderedDict(),'DQ Heroes II':collections.OrderedDict()}
for g,f in(('DQ Heroes','dqh1_text.csv'),('DQ Heroes II','dqh2_text.csv')):
    for r in csv.DictReader(open(f,encoding='utf-8')):
        if r['lang']!='English': continue
        PS[g][(r['entry'],r['table'],int(r['row']) if r['row'].isdigit() else r['row'],r['col'])]=r['text']
    print(g,len(PS[g]),list(PS[g].items())[:1])
big={g:'\n'.join(n(v) for v in d.values()) for g,d in PS.items()}
bigb={g:'\n'.join(bare(v) for v in d.values()) for g,d in PS.items()}
own=[]
for r in ROWS:
    g=r[1]
    if g not in PS: continue
    t=FINAL[r[0]]
    if not t or not t.strip(): continue
    if n(t) in big[g] or bare(t) in bigb[g]: continue
    own.append(r)
c=collections.Counter((r[1],str(r[5]),str(r[13]).split(';')[-1][:45] if ';' in str(r[13]) else re.sub(r'\(.*?\)','',str(r[13]))[:45]) for r in own)
print(len(own)); [print(v,k) for k,v in c.most_common(60)]
pickle.dump([r[0] for r in own],open('own.pkl','wb'))
