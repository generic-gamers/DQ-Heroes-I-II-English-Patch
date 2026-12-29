s=open('/tmp/w/gap2.py').read().split("show(0x8c5450")[0]
exec(s)
import collections
W=set(int(x,16)-4 for x in re.findall(r'S\((0x[0-9a-f]+)',open('/tmp/w/port/tab.c').read()))
for sf in sorted(set(al.values())):
    p=[k for k in al if al[k]==sf][0]
    if not 0x8c0000<=sf<0xb00000: continue
    a=[c for c in swcalls(sf,nx(S_,sf)) if c[0] not in W]; b=pscalls(p,nx(allp,p))
    A_=collections.Counter(c[2] for c in a if c[2] not in(0.0,'?')); B_=collections.Counter(c[2] for c in b if isinstance(c[2],float) or (isinstance(c[2],int) and c[2]))
    if A_ and set(A_)!=set(B_):
        print('SW',hex(sf),'PS4',hex(p))
        for c in a: print('     SW ',hex(c[0]),'cap',c[1],'MAX',c[2],'f',c[3],c[4],'al',c[5],c[6])
        for c in b: print('     PS4',hex(c[0]),'cap',c[1],'MAX',str(c[2])[-25:],'f',c[3],'al',c[5],c[6])
