import sys; sys.path[:0]=['/tmp/w','/tmp/w/ps4cmp']
from subload import *
import re,collections,pickle,openpyxl
print('@')
dec=lambda v:v.decode('utf-8','replace') if isinstance(v,bytes) else v
F={'I':{}, 'II':{}}
def add(g,src,r):
    r=[dec(x) for x in r]
    if len(r)>=8 and isinstance(r[0],str) and r[0] and (r[3] or r[6]): F[g].setdefault(r[0].lower(),collections.defaultdict(list))[(r[3],r[4],r[6],r[7])].append(src)
for i,r in enumerate(raw.tabs(raw.ent(raw.P1,1))[0]['rows']): add('I',(1,i),r)
for e in range(26,177,5):
    try: T=raw.tabs(raw.ent(raw.P2,e))
    except Exception: continue
    for t in T:
        for i,r in enumerate(t['rows']): add('II',(e,i),r)
for g in F:
    dup={k:dict(v) for k,v in F[g].items() if len(v)>1}
    print(g,'names',len(F[g]),'same name, different forms',len(dup)); 
    for k,v in list(dup.items())[:12]: print('   ',k,v)
# where do these names sit on the Switch patched text
P=pickle.load(open('/tmp/w/sub/te_new_1.pkl','rb'))
for pre,g in(('/dqh1/','I'),('/dqh2/','II')):
    c=collections.Counter(); seen=set(); cap=collections.Counter()
    for (p,e),d in P.items():
        if p!=pre: continue
        try: T=raw.tabs(d)
        except Exception: continue
        for t in T:
            for r in t['rows']:
                for v in r:
                    v=dec(v)
                    if isinstance(v,str) and v.strip().lower() in F[g]: c[e]+=1; seen.add(v.strip().lower())
    print(pre,'names found on Switch',len(seen),'of',len(F[g]),c.most_common(14)); print('  missing',sorted(set(F[g])-seen)[:25])
# affected rows
W=set("TT-02754 TT-03544 TT-03596 TT-03638 TT-03642 TT-03649 TT-03732 TT-03771 TT-18954 TT-18967 TT-18995 TT-19010 TT-19025 TT-19074 TT-19249 TT-19548 TT-19555 TT-20103 TT-21820 TT-21821 TT-21826 TT-21831 TT-21832 TT-21834 TT-21835 TT-21838 TT-23224 TT-23744 TT-24107 TT-24503".split())
wb=openpyxl.load_workbook('/mnt/attach/outputs/DQ_Heroes_I-II_Translation_Table.xlsx',read_only=True)
A=collections.defaultdict(list); codes=collections.Counter()
for s in wb:
    for r in s.iter_rows(values_only=True):
        if not(r and str(r[0]).startswith('TT-') and r[12]) or r[0] in W: continue
        t=str(r[12]); I=re.findall(r'\\eI(.)..',t); j=str(r[11] or '')
        k='name' if any(x!='0' for x in I) else ('only number/gender' if re.search(r'\\eE[0-9A-Z]',t) else None)
        if k: A[(r[1],k)].append((r[0],str(r[5]),t.replace('\n',' ')[:110])); codes.update(r[1][-2:]+x for x in I)
for k,v in A.items(): print(k,len(v),v[len(v)//2])
print(codes); pickle.dump(dict(A),open('/tmp/w/sub/aff.pkl','wb'))
