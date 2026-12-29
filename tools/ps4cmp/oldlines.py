import sys,glob,struct,json,pickle,re,collections; sys.path[:0]=['/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib']; sys.dont_write_bytecode=True
import ld; from textbuild import xl_parse,container_parse
R='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/'; F='/tmp/w/t23/files/'; info=json.load(open(F+'info.json'))
AUD={(r[1],r[2],r[3],r[4],r[5]):r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb'))}
f='dqh1_Undub'; nm='dqh1'; add0=b''.join(open(p,'rb').read() for p in sorted(glob.glob(R+f'data/{nm}.add.[0-9][0-9][0-9]'))); o0=json.load(open(R+'data/manifest.json'))[nm]['orig_bin_size']
old=list(struct.iter_unpack('<QQQQ',open(F+f+'.idx_old','rb').read())); new=list(struct.iter_unpack('<QQQQ',open(F+f+'.idx_new','rb').read())); blob=open(F+f+'.add','rb').read(); base=info[f]['base']
def get(x,b,o): return bytes(ld.kt_decompress(b[x[0]-o:x[0]-o+x[2]])) if x[3] else b[x[0]-o:x[0]-o+x[1]]
c=collections.Counter(); out=[]
for e in (3,4,5,6,7,8,9,10):
    a,b=get(old[e],add0,o0),get(new[e],blob,base)
    T=[[xl_parse(d[o:o+s],'cp932')['rows'] if d[o:o+4]==b'XL\x13\0' else None for o,s in container_parse(d)] for d in (a,b)]
    for t,(x,y) in enumerate(zip(*T)):
        for ri,(p,q) in enumerate(zip(x or[],y or[])):
            for ci,(u,v) in enumerate(zip(p,q)):
                if isinstance(u,bytes):
                    A,B=u.strip().count(b'\n')+1,v.strip().count(b'\n')+1; k=AUD.get(('/dqh1/',e,t,ri,ci)); j=k[7].count('\n')+1 if k else 0
                    if B>A and B>j: c[(e,ci,j,A,B)]+=1; out.append((k and k[0],e,ri,ci,j,A,B,v.decode('cp932','replace')[:90]))
print(c); [print(o) for o in out if o[1]!=4][:60]
for k,r in AUD.items():
    if k[0]=='/dqh1/' and ('strategic\n' in r[8] or 'carefully\ndesigned' in r[8]): print(r)
