import os,sys,struct,pickle,zlib,collections,json
os.environ.update(DQH_WORK='/tmp/w/db',DQH_TT_XLSX='/mnt/attach/outputs/DQ_Heroes_I-II_Translation_Table.xlsx',DQH_MAIN='/tmp/w/pt/main_upd.bin',DQH_PS4='/mnt/attach/outputs/DQH_session_backup_2026-11-23/scratchpad/rt/work/ps4')
T='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'; sys.path[:0]=[T,T+'/lib']
from textbuild import *
D='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/data/'
import glob
ORIG={'/dqh1/':3261524480,'/dqh2/':3740846848}
def kt_dec(z):
    ch,n,tot=struct.unpack_from('<III',z); sz=struct.unpack_from('<%dI'%n,z,12); p=12+4*n; o=b''
    for s in sz:
        p=(p+0x7f)&~0x7f; c=z[p:p+s]; p+=s
        exp=min(ch,tot-len(o))
        if s==exp and struct.unpack_from('<I',c)[0]+4!=s: o+=c
        else: o+=zlib.decompress(c[4:4+struct.unpack_from('<I',c)[0]])
    assert len(o)==tot; return o
def shipped(pre):
    nm=pre.strip('/'); idx=list(struct.iter_unpack('<QQQQ',open(D+nm+'.idx','rb').read()))
    blob=b''.join(open(f,'rb').read() for f in sorted(glob.glob(D+nm+'.add.*'))); out={}
    for e,(o,raw,z,c) in enumerate(idx):
        if o>=ORIG[pre] and z:
            b=blob[o-ORIG[pre]:o-ORIG[pre]+z]; out[e]=(kt_dec(b) if c else b); assert len(out[e])==raw
    return idx,blob,out
def tabs(d):
    r=[]
    for o,s in container_parse(d):
        x=d[o:o+s]; r.append(xl_parse(x,'utf-8') if x[:4]==b'XL\x13\x00' else x)
    return r
if __name__=='__main__':
    idx,blob,S=shipped('/dqh2/'); TE=[e for e in list(range(3,52))+[916,917] if e in S]
    print('entries',len(S),'text',len(TE)); pickle.dump({e:S[e] for e in TE},open('shipped_text.pkl','wb'))
    aud=pickle.load(open('/mnt/attach/outputs/DQH_session_backup_2026-11-23/scratchpad/rt/work/build/text_aud.pkl','rb'))
    A={(a[2],a[3],a[4],a[5]):a for a in aud if a[1]=='/dqh2/'}; print('audit rows',len(aud),len(A))
    C={'/dqh2/':{}}; hit=0; rt=0
    for e in TE:
        d=S[e]; pt=tabs(d); subs=[]; x=-1
        assert container_build([t if isinstance(t,bytes) else xl_build(t) for t in pt])==d,('roundtrip',e); rt+=1
        for t in pt:
            if isinstance(t,bytes): subs.append(t); continue
            x+=1
            for ri,row in enumerate(t['rows']):
                for ci,(ty,v) in enumerate(zip(t['types'],row)):
                    a=A.get((e,x,ri,ci))
                    if ty==0 and a:
                        j=a[7]; 
                        if b'\r\n' in v: j=j.replace('\n','\r\n')
                        row[ci]=j.replace('\\e',ESC).encode('utf-8'); hit+=1
            subs.append(xl_build(t))
        C['/dqh2/'][e]=container_build(subs)
    print('round trip ok',rt,'cells set back to Japanese',hit); pickle.dump(C,open('cache/entries.pkl','wb'))
