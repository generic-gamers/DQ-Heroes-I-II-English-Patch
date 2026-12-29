import pickle,bisect,a64,struct
import sz,psz
C=pickle.load(open('/tmp/w/d1ps4_calls.pkl','rb')); st=pickle.load(open('/tmp/w/d1ps4_wrapfn.pkl','rb'))[0]
SW,_=pickle.load(open('/tmp/w/d1sw_consts.pkl','rb')); SW=sorted(SW)
PB=sorted(C[0x197d50])
pairs=[(0x178bc4,0x174747),(0x17e028,0x17a6d7),(0x183924,0x17c453),(0x1886d0,0x17fa42),(0x196480,0x188eda),(0x1b167c,0x1aef08),(0x1bb860,0x1b45ba),(0x1bdf90,0x1b5b83),(0x1e6cf0,0x1d3478),(0x1fbaa0,0x1e5acf),(0x296de8,0x282f7b),(0x18db60,0x183334),(0x18d078,0x183c35),(0x1c6c94,0x1ba153),(0x197024,0x18ab04),(0x17108c,0x16ff29),(0x16e348,0x1e1a1a),(0x205e08,0x1ef954),(0x282f3c,0x2ba336)]
for s,p in pairs:
    f=a64.fstart(s); sc=[x for x in SW if x>=f and a64.fstart(x)==f]
    g=st[bisect.bisect_right(st,p)-1]; e=st[bisect.bisect_right(st,p)]; pc=[x for x in PB if g<=x<e]
    def ssz(c):
        r=sz.rep_(c); v=[x[0] for x in r.values() if x[0] and x[0]>=16]; return v[0] if v else None
    Z=psz.sizes(set(pc),g)
    print(hex(s),hex(p)); print('   SW',[(hex(c),ssz(c)) for c in sc]); print('   PS',[(hex(c),(Z.get(c) or (0,None))[1]) for c in pc])
