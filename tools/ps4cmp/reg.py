import sys,glob,struct,json,pickle,re,collections; sys.path[:0]=['/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib']; sys.dont_write_bytecode=True
import ld; from textbuild import xl_parse,container_parse
R='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/'; F='/tmp/w/t23/files/'; info=json.load(open(F+'info.json')); C=pickle.load(open('/tmp/w/trial_new/cache/entries.pkl','rb'))
MSG={(g,e,ri) for tt,g,e,tno,ri,*_ in pickle.load(open('/tmp/w/trial_new/build/name_messages.pkl','rb'))}
def tabs(d,enc): return [xl_parse(d[o:o+s],enc)['rows'] if d[o:o+4]==b'XL\x13\0' else None for o,s in container_parse(d)]
norm=lambda b:re.sub(rb'\s+',b' ',b).strip()
for f in ('dqh1_Undub','dqh2_Undub'):
    i=info[f]; nm=i['game']; pre=f'/{nm}/'; enc='cp932' if nm=='dqh1' else 'utf-8'; add0=b''.join(open(p,'rb').read() for p in sorted(glob.glob(R+f'data/{nm}.add.[0-9][0-9][0-9]')))
    man=json.load(open(R+'data/manifest.json')); o0=man[nm]['orig_bin_size']; old=list(struct.iter_unpack('<QQQQ',open(F+f+'.idx_old','rb').read())); new=list(struct.iter_unpack('<QQQQ',open(F+f+'.idx_new','rb').read())); blob=open(F+f+'.add','rb').read()
    get=lambda x,buf,o: (ld.kt_decompress(buf[x[0]-o:x[0]-o+x[2]]) if x[3] else buf[x[0]-o:x[0]-o+x[1]])
    assert [k for k,(a,b) in enumerate(zip(old,new)) if a!=b]==i['entries']
    for e in i['entries']:
        if e in (58,122): continue
        b=get(new[e],blob,i['base']); a=get(old[e],add0,o0) if old[e][0]>=o0 else C[pre][e]
        A,B=tabs(bytes(a),enc),tabs(bytes(b),enc); assert len(A)==len(B); c=collections.Counter(); ex=[]
        for x,y in zip(A,B):
            if x is None: continue
            assert len(x)==len(y)
            for ri,(p,q) in enumerate(zip(x,y)):
                for u,v in zip(p,q):
                    if u==v: continue
                    if not isinstance(u,bytes): c['NUMBER']+=1; continue
                    if (pre,e,ri) in MSG: c['name message']+=1; continue
                    k='layout only' if norm(u)==norm(v) else 'capital only' if norm(u).lower()==norm(v).lower() else 'now empty' if not v else 'wording'
                    c[k]+=1
                    if k in('wording','now empty') and e not in(101,917): ex.append((ri,k,u.decode(enc),v.decode(enc)))
        print(nm,e,dict(c)); [print('     ',z) for z in ex]
