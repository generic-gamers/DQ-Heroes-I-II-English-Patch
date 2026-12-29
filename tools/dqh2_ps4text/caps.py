import pickle,re,bisect,collections
from feat import sw,si,swf
def fstart(a): return swf[bisect.bisect_right(swf,a)-1]
def src(i,reg,depth=0,lim=1500):
    """trace register value backwards linearly"""
    f=fstart(sw[i][0]); j=i-1; n=0
    w='w'+reg[1:]; x='x'+reg[1:]
    while j>0 and sw[j][0]>=f and n<lim:
        a,m,o=sw[j]; d=o.split(',')[0].strip()
        if m=='bl' and int(reg[1:])<=18: 
            return ('ret' if reg[1:]=='0' else 'clobber',hex(a),o)
        if d in(w,x) and m not in('str','strb','strh','stp','cmp','cbz','cbnz','tbz','tbnz','stur','cmn','tst','ccmp') :
            mm=re.match(r'[wx]\d+, #(0x[0-9a-f]+|-?\d+)$',o)
            if m=='mov' and mm: return ('imm',int(mm.group(1),0),hex(a))
            mm=re.match(r'[wx]\d+, ([wx]\d+)$',o)
            if m=='mov' and mm and depth<4: return src(j,mm.group(1),depth+1)
            return (m,o,hex(a))
        if m=='ldp' and (w in o.split('[')[0] or x in o.split('[')[0]): return (m,o,hex(a))
        j-=1;n+=1
    return ('param',reg)
R=[]
for i,(a,m,o) in enumerate(sw):
    if m=='bl' and o in('#0x8af9dc','#0x8c1080'):
        R.append((a,o[1:],fstart(a),src(i,'w3')))
pickle.dump(R,open('caps.pkl','wb'))
if __name__=='__main__':
    c=collections.Counter(r[3][0] for r in R); print(len(R),c)
    ic=collections.Counter(r[3][1] for r in R if r[3][0]=='imm'); print(sorted(ic.items()))
    for r in R:
        if r[3][0]!='imm': print(hex(r[0]),r[1],hex(r[2]),r[3])
    print('imm>=30:',[(hex(r[0]),hex(r[2]),r[3][1]) for r in R if r[3][0]=='imm' and r[3][1]>=30])
