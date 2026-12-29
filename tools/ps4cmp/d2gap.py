import re,struct,pickle,bisect,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('/tmp/w/maxsw.py').read()); exec(open('/tmp/w/maxw.py').read())
exec(open('/tmp/w/fnof.py').read().split('for t in sys.argv')[0])
def fstart(a): return S_[bisect.bisect_right(S_,a)-1]
S_=sorted(T)
def zero(a,reg,lo):  # value of sN held in a callee saved register: look for its setting anywhere in the function before a
    n=re.sub(r'\D','',reg.split('.')[0])
    for b in range(a-4,lo,-4):
        i=dis(b)
        if i and re.match(rf'(s{n}|d{n}|v{n}\.16b), ',i.op_str) and i.mnemonic in('fmov','mov','ldr','movi','fadd','fmul','fsub','ldp'):
            return 0 if 'wzr' in i.op_str or i.op_str.endswith('#0') else i.mnemonic+' '+i.op_str
    return '?'
sw={}
for a,t,v,cap in R:
    lo=fstart(a)
    if isinstance(v,str) and v.startswith('reg'): v=zero(a,v[4:],lo)
    sw.setdefault(lo,[]).append((a,v,cap))
PF=sorted(p for _,p,_ in pickle.load(open('/tmp/w/align.pkl','rb'))); al={p:s for s,p,_ in pickle.load(open('/tmp/w/align.pkl','rb'))}
allp=sorted({x for x in pickle.load(open('/tmp/w/feat.pkl','rb'))[1] and [f for f,v,c in pickle.load(open('/tmp/w/feat.pkl','rb'))[1]]})
tabs=set(int(x,16) for x in re.findall(r'/\* .*?(0x[0-9a-f]{6})',open('/tmp/w/port/tab.c').read()))
rows=[];unm=0
for a,b,v,cap in P:
    if v==0 or b=='0x8b0710' or a<0x8bc000 or a in tabs: continue
    f=allp[bisect.bisect_right(allp,a)-1]; s=al.get(f)
    if s is None: unm+=1; continue
    c=sw.get(s,[]); rows.append((hex(a),v,cap,hex(s),[(hex(x),y) for x,y,_ in c]))
allzero=[r for r in rows if r[4] and all(y==0 for _,y in r[4])]
some=[r for r in rows if any(y==0 for _,y in r[4]) and r not in allzero]
print('PS4 limits outside the wrap table',len(rows)+unm,'| Switch function known',len(rows),'| there every call has limit 0:',len(allzero),'| some calls 0:',len(some),'| function not paired:',unm)
print('distinct Switch functions, all zero:',len({r[3] for r in allzero}))
for r in allzero: print(r[0],r[1],'cap',r[2],'->',r[3],[x for x,_ in r[4]][:6])
