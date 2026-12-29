# Lines without PS4 text: hand-made line breaks removed (after test_26a). Old and new text in the real builder at the PS4 window widths: never more lines, never too wide.
from d2five import *
OLD={r[0]:r[8] for r in pickle.load(open('/tmp/w/build_t26/text_aud.pkl','rb')) if r[1]=='/dqh2/' and isinstance(r[8],str)}
CH=[r for r in A if r[8]!=OLD[r[0]]]
WIN={42:[(0x8eb384,800,30.)],36:[(0x8eb384,800,30.),(0x9f9fd8,600,30.)],37:[(0x8eb384,800,30.),(0x8f62a4,660,30.)],46:[(0x8f62a4,660,30.),(0x8eb384,800,30.)],38:[(0x8f2ec0,376,30.)],45:[(0x97185c,490,30.),(0xa110f8,450,30.)],
 8:[(0x935ef4,690,30.)],44:[(0x935ef4,690,30.),(0x97a964,596,30.)],24:[(0x988244,644,30.)],20:[(0xa3bf68,510,30.),(0x8f115c,450,30.)]}
if __name__=='__main__':
    e=Emu(build17.final()); print('changed texts',len(CH)); C=collections.Counter(); bad=[]; ex=[]
    for r in CH:
        for ra,w,f in WIN.get(r[2],[(0x98ec00,318,30.),(0x930b88,300,30.),(0x9a2b98,360,30.)]):
            t=lambda s:re.sub('%s','Knight aberrant',s).replace('%d','25')
            o=run(e,ra,f,0.,float(w),t(OLD[r[0]])); n=run(e,ra,f,0.,float(w),t(r[8])); C[(r[2],w,'fewer' if n[0]<o[0] else 'same' if n[0]==o[0] else 'MORE')]+=1
            if n[0]>o[0] or n[1]>max(w+26,o[1]): bad.append((r[0],w,o,n,r[8][:70]))
            if n[0]<o[0] and len(ex)<6: ex.append((r[0],w,o[0],n[0],r[8][:60]))
    for k,v in sorted(C.items()): print(k,v)
    print('worse than before',len(bad)); [print(b) for b in bad[:15]]; [print('better',x) for x in ex]
