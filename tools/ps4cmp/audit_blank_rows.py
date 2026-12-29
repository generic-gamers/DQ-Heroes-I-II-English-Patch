import pickle
from ps4_raw_text import *
L=pickle.load(open('/tmp/w/tt_rows.pkl','rb'))[1:]
import collections
c={}
def ptab(g,e):
    if (g,e) not in c:
        try: c[g,e]=tabs(ent(P1 if g=='DQ Heroes' else P2,int(e)))
        except Exception as x: c[g,e]=repr(x)
    return c[g,e]
G=collections.defaultdict(list)
for r in L: G[(r[1],str(r[4]),str(r[5]),str(r[6]),str(r[8]))].append(r)
n=0; un=collections.Counter()
for k,rs in G.items():
    rs.sort(key=lambda r:int(r[7] or 0)) if all(str(x[7]).isdigit() for x in rs) else None
    for i,r in enumerate(rs):
        if r[10] is not None or r[12] is None or not str(r[12]).strip(): continue
        # nearest paired neighbours with the same offset
        a=next((x for x in rs[i-1::-1] if x[10] is not None),None) if i else None
        b=next((x for x in rs[i+1:] if x[10] is not None),None)
        if not a or not b or a[9]!=b[9]: continue
        try: oa=int(a[7])-int(a[10]); ob=int(b[7])-int(b[10])
        except: continue
        if oa!=ob: un['offset changes']+=1; continue
        t=ptab(r[1],a[9])
        if isinstance(t,str): un[t[:40]]+=1; continue
        row=int(r[7])-oa
        try: v=t[0]['rows'][row]
        except IndexError: un['range']+=1; continue
        col=0 if r[8] in('Name/Text','C0') else None
        if col is None: un['col '+str(r[8])]+=1; continue
        un['checked']+=1
        if not v[col].strip(): print(r[0],r[1],r[5],r[7],'PS4 e%s r%d blank'%(a[9],row),repr(r[11])[:50],'->',repr(r[12])[:60]); n+=1
        else: print('  NOT blank',r[0],r[11][:30],r[12][:40],v[col][:60])
print(n,un)
