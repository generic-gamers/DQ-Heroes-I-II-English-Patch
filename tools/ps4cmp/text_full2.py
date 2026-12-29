from full import *; import openpyxl,os
def load(p,pk):
    if os.path.exists(pk): return pickle.load(open(pk,'rb'))
    rows=[]
    for ws in openpyxl.load_workbook(p,read_only=True).worksheets:
        it=ws.iter_rows(values_only=True); h=next(it,None)
        if h and 'ID' in h and 'English' in h: rows+=[r for r in it if r and r[0]]
    pickle.dump(rows,open(pk,'wb')); return rows
OLD=load('/mnt/attach/outputs/DQ_Heroes_I-II_Translation_Table.xlsx','old.pkl')
def bad(rows):
    o=[]
    for r in rows:
        if r[1] not in PS: continue
        t=fe(r)[0]
        if t and t.strip() and not (n(t) in big[r[1]] or bare(t) in bigb[r[1]]): o.append(r[0])
    return o
if __name__=='__main__':
    a=bad(OLD); print('old table: rows',len(OLD),'not PS4 text',len(a)); b=set(pickle.load(open('own.pkl','rb')))
    print('only with new table',len(b-set(a)),'only with old',len(set(a)-b))
    N={r[0]:r for r in ROWS}; O={r[0]:r for r in OLD}
    d=[k for k in N if k in O and fe(N[k])[0]!=fe(O[k])[0]]; print('final text differs between tables',len(d))
    for k in d[:3]+d[-3:]: print(k,repr(fe(O[k])[0])[:120],'|',repr(fe(N[k])[0])[:120])
    c=collections.Counter((N[k][1],str(N[k][5]),re.sub(r'\(.*?\)','',str(N[k][13]))[:70]) for k in a if k in N)
    for k,v in c.most_common(70): print(v,k)
