import sys,json,struct,collections,re
sys.path[:0]=['/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib']
import ld; from textbuild import xl_parse,container_parse
def ents(F):
    info=json.load(open(F+'info.json')); O={}
    for n,i in info.items():
        E=list(struct.iter_unpack('<QQQQ',open(F+n+'.idx_new','rb').read())); a=open(F+n+'.add','rb').read()
        for e in i['entries']:
            off,sz,cs,c=E[e]; z=a[off-i['base']:off-i['base']+cs]; O[(n,e)]=ld.kt_decompress(z) if c else z
    return O
A=ents('/mnt/attach/outputs/Freeze_Tests/test_23a/files/'); B=ents('/tmp/w/t24/files/'); print('same entry sets',set(A)==set(B))
norm=lambda b: re.sub(rb'\s+',b' ',b.replace(b'\n\x1bR',b'\n')).strip() if isinstance(b,bytes) else b
for k in sorted(B):
    if A.get(k)==B[k]: continue
    enc='cp932' if k[0].startswith('dqh1') else 'utf8'
    try: ta,tb=[[xl_parse(d[o:o+s],enc)['rows'] if d[o:o+4]==b'XL\x13\0' else None for o,s in container_parse(d)] for d in (A[k],B[k])]
    except Exception as x:
        try: ta,tb=[[xl_parse(d,enc)['rows']] for d in (A[k],B[k])]
        except Exception as y: print(k,'unparsed',y); continue
    c=collections.Counter(); ex=[]
    assert len(ta)==len(tb)
    for x,y in zip(ta,tb):
        if x is None: continue
        assert len(x)==len(y)
        for i,(r,s) in enumerate(zip(x,y)):
            if r==s: continue
            f=lambda r:[norm(v.encode() if isinstance(v,str) else v) for v in r]
            if f(r)==f(s): c['layout']+=1; (k in(("dqh1_Undub",10),("dqh1_Undub",5))) and print(r,s)
            else: c['wording']+=1; ex.append((i,[(p,q) for p,q in zip(r,s) if p!=q]))
    print(k,dict(c),"" if "Dub" in k[0] and "Un" not in k[0] else str(ex)[:6000])
