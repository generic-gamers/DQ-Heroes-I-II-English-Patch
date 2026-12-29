import struct,sys,re
sys.path[:0]=['/tmp/w/ps4cmp','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib']
import raw,ld
B=raw.B; PART=157286400
NS='DQ Heroes I+II (NSW) (Japan)/0100CD3000BDC000/romfs/'
def rd(p,off,n):
    o=off+32; out=b''
    while n:
        k,r=divmod(o,PART); m=min(n,PART-r)
        with open(B+p+f'LINKDATA.7z.{k+1:03d}','rb') as f: f.seek(r); b=f.read(m)
        assert len(b)==m,(p,k+1); out+=b;o+=m;n-=m
    return out
def entry(p,e):
    o,s,c,f=ld.idx(B+p+'LINKDATA.IDX')[e]; d=rd(p,o,c if f else s); return ld.kt_decompress(d) if f else d
rec=lambda t:[struct.unpack_from('<iiHBB',t,i*12) for i in range(len(t)//12)]
txt=lambda p,e:[r[0].decode() for r in raw.tabs(raw.ent(p,e))[0]['rows']]
PE={'I':(raw.P1,6236,151),'II':(raw.P2,7105,398)}
def ps4en(g):
    p,e,t=PE[g]; d=entry(p,e); c=ld.container(d); return rec(c[0]) if c else rec(d[12:]),txt(p,t),d
