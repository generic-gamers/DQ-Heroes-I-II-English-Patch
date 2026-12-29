import sys,pickle,bisect,re
sys.path.insert(0,'/tmp/w')
import a64
SW,SWC=pickle.load(open('/tmp/w/d1sw_consts.pkl','rb'))
SW=sorted(SW)
I=pickle.load(open('/tmp/w/d1ps4_ins.pkl','rb')); idx={x[0]:k for k,x in enumerate(I)}
C=pickle.load(open('/tmp/w/d1ps4_calls.pkl','rb')); PB=sorted(C[0x197d50])
starts,_=pickle.load(open('/tmp/w/d1ps4_wrapfn.pkl','rb'))
W=pickle.load(open('/tmp/w/d1ps4_wrapcalls.pkl','rb')); WC={c for f,c,_,_ in W}
tab=open('/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/namefmt/wrap1.c').read()
ST=set(int(x,16)-4 for x in re.findall(r'S\((0x[0-9a-f]+), *\d+\)',tab.split('maxw[]')[0]))
MX=set(int(x,16)-4 for x in re.findall(r'S\((0x[0-9a-f]+), *[\d +]+\)',tab.split('maxw[]')[1]))
def swfn(a):
    s=a64.fstart(a)
    return s
def swcalls(a):
    s=swfn(a); nx=[x for x in SW if x>s]
    # end = next function start after s: use fstart of following calls
    out=[]
    for x in SW:
        if x>=s and swfn(x)==s: out.append(x)
    return s,out
def pscalls(f):
    nx=starts[bisect.bisect_right(starts,f)] if bisect.bisect_right(starts,f)<len(starts) else 1<<40
    return [c for c in PB if f<=c<nx]
