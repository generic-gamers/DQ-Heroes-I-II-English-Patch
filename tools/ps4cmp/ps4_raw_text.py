import lzma,struct,sys
sys.path[:0]=['/home/claude/w/pt','/mnt/user-data/outputs/DQHeroes-I-II-English-Patch/tools/lib']
from xl import TSZ,TFMT
def xl_parse(x, enc):
    ncol=x[6]; nrow,rsz,hsz=struct.unpack_from('<HHI',x,8); types=list(x[0x10:0x10+ncol])
    rows=[]; p=hsz
    for r in range(nrow):
        row=[]; q=p
        for t in types:
            v=struct.unpack_from('<'+TFMT[t],x,q)[0]
            if t==0:
                s=hsz+v; e=x.index(b'\0',s); v=x[s:e]
            row.append(v); q+=TSZ[t]
        rows.append(row); p+=rsz
    offs=[]; q=hsz
    for r in range(nrow):
        qq=q
        for t in types:
            if t==0: offs.append(struct.unpack_from('<I',x,qq)[0])
            qq+=TSZ[t]
        q+=rsz
    align=2 if offs and all(o%2==0 for o in offs) and len(x)>hsz+nrow*rsz+sum(1 for _ in offs)*0 and any(o%4==2 for o in offs) else 1
    return dict(hdr=x[:hsz],ncol=ncol,nrow=nrow,rsz=rsz,hsz=hsz,types=types,rows=rows,align=align)
def container_parse(d):
    n=struct.unpack_from('<I',d)[0]
    pairs=[struct.unpack_from('<II',d,4+8*i) for i in range(n)]
    return pairs

B='/mnt/user-data/uploads/DQ Heroes I+II/'
def head(p,n): return open(B+p+'LINKDATA.7z.001','rb').read(32+n)[32:]
def ent(p,e):
    o,s=struct.unpack_from('<2Q',open(B+p+'LINKDATA.IDX','rb').read(),e*32); return head(p,o+s)[o:o+s]
P1='DQ Heroes (PS4) (USA)/CUSA02769/'; P2='DQ Heroes II (PS4) (USA)/CUSA06740/'
def tabs(d,enc='utf-8'):
    if d[:4]==b'XL\x13\x00': return [xl_parse(d,enc)]
    return [xl_parse(d[o:o+s],enc) for o,s in container_parse(d) if d[o:o+4]==b'XL\x13\x00']
if __name__=='__main__':
    d=ent(P1,1); print('DQH1 e1',d[:32].hex()); t=tabs(d)
    print([ (x['nrow'],x['types']) for x in t][:4])
    for r in (2807,2808,2809,2810,2811,2812,2830,2881,2882,2883,3022,3118): print(r,t[0]['rows'][r])
    d=ent(P2,146); print('DQH2 e146',d[:32].hex()); t=tabs(d)
    print([ (x['nrow'],x['types']) for x in t][:4])
    for x in t[:1]:
        for r in (806,807,808,823,824,825,855,856,857,863,864,865,866,867,881,887,1101): print(r,x['rows'][r])
