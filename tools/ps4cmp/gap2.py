import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/tmp/w/pairs.py').read().split("if __name__=='__main__'")[0])
nx=lambda L,x:L[bisect.bisect_right(L,x)]
def show(lo,hi,plist):
    print(f'### SW {lo:#x}-{hi:#x}')
    for p in plist:
        f=allp[bisect.bisect_right(allp,p)-1]; 
        for c in pscalls(f,nx(allp,f)): print('   PS4',hex(c[0]),'*' if c[0] in plist else ' ','cap',c[1],'MAXW',c[2],'font',c[3],'al',c[5],c[6],c[7])
    fs=[x for x in S_ if lo<=x<hi]
    for s,e in zip(fs,fs[1:]+[hi]):
        r=swcalls(s,e)
        if r: print('  fn',hex(s),'paired' if s in al.values() else 'FREE')
        if r and s not in al.values():
            for c in r: print('     SW',hex(c[0]),'cap',c[1],'MAXW',c[2],'font',c[3],c[4],'al',c[5],c[6])
show(0x8c5450,0x8c6f4c,[0x8c15ad]); show(0x8cd674,0x8ce404,[0x8c8fc5]); show(0x8d1914,0x8d9c14,[0x8cf2c6,0x8cff21]); show(0x8dc73c,0x8de294,[0x8dd747]); show(0x8df0a0,0x8dfdc8,[0x8e11f0]); show(0x8e22a0,0x8e3894,[0x8e5910]); show(0x8fd370,0x8fd870,[0x904d69,0x9056ad]); show(0x935cfc,0x93ec48,[0x94c7fd]); show(0x96c688,0x96ec70,[0x990c95]); show(0x9768d0,0x979170,[0x99d941])
show(0x96336c,0x965200,[0x981f25])
