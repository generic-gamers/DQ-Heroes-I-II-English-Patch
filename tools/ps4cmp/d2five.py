# DQH2 windows added to the wrap table in build 31: old and new program side by side (builder called with the return address of each window)
import sys,pickle,collections,struct,re
from emu import *
sys.path.insert(0,'/tmp/w/port'); import build17
def ips(p):
    d=open(p,'rb').read(); assert d[:5]==b'IPS32'; o=5; r=[]
    while d[o:o+4]!=b'EEOF':
        a=int.from_bytes(d[o:o+4],'big'); n=int.from_bytes(d[o+4:o+6],'big'); o+=6
        if n: r.append((a-0x100,d[o:o+n])); o+=n
        else: k=int.from_bytes(d[o:o+2],'big'); r.append((a-0x100,d[o+2:o+3]*k)); o+=3
    return r
A=[r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb')) if r[1]=='/dqh2/' and isinstance(r[8],str) and r[8] and r[8][:1]!='\x02']
S=lambda ent,col,ids=None: [r for r in A if r[2]==ent and r[5]==col and (ids is None or r[4] in ids)]
W=[('Control Method',0x900cd0,30.,6.,1920.,600,2,S(36,0,(1035,1036))),
   ('panel 0x935ef0 (entry 8, column 2)',0x935ef4,30.,12.,690.,690,0,S(8,2)),
   ('panel 0x96ca6c',0x96ca70,30.,12.,690.,690,0,S(36,0,(0x523,0x524))+S(8,2)),
   ('help 0x983c10',0x983c14,30.,10.,450.,480,0,S(36,0,range(1255,1261))),
   ('name label 0xac19ac (monster names)',0xac19b0,20.,4.,200.,200,0,S(5,0)+S(6,0))]
Q=0x31320000
def run(e,ra,size,spc,s0,t):
    e.setup(size,0,0,1,0,1920.,spc); e.quads(Q,400); n=e.call(0x8af9dc,[STATE,Q,e.text(t),400,0],f0=s0,lr=ra)
    D=[d for d in e.draw(Q,n)][::2] if n else []
    if not D: return 0,0,0
    ys=sorted({round(d[0][1]) for d in D}); base=[]
    for y in ys:
        if not base or y-base[-1]>12: base.append(y)
    return len(base),max(d[0][2] for d in D),min((d[0][3]-d[0][1]) for d in D)
if __name__=='__main__':
    E={k:Emu(ips(p) if p else build17.final()) for k,p in (('build 30','/tmp/w/port/internal_30.ips'),('new',None))}
    for nm,ra,sz,sp,s0,w,L,T in W:
        for k,e in E.items():
            R=[(run(e,ra,sz,sp,s0,r[8]),r) for r in T]; 
            if not R: continue
            print(f'{nm:38}{k:9} texts {len(R)}, lines {dict(collections.Counter(x[0][0] for x in R))}, widest {max(x[0][1] for x in R):.0f} of {w}, wider than the window {sum(x[0][1]>w+24 for x in R)}')
            if k=='new': jl=max(r[7].count(chr(10))+1 for x,r in R); print('   most Japanese lines',jl,'| over that:',[(r[0],x[0]) for x,r in R if x[0]>jl][:8])
