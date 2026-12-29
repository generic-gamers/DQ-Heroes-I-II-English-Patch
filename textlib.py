# SPDX-License-Identifier: GPL-3.0-or-later
"""Text rebuild for the DQ Heroes I-II English patch: English string tables applied to the user's own Japanese entries."""
import struct, zlib
TSZ={0:4,1:4,2:2,3:1,4:4,5:2,6:4,7:4,8:2,9:1}
TFMT={0:'I',1:'i',2:'H',3:'B',4:'I',5:'h',6:'I',7:'f',8:'h',9:'b'}
def container(d):
    """count container: (form, offsets, sizes); form A = n, off[n], size[n]; form B = n, (off,size)[n]"""
    n=struct.unpack_from('<I',d)[0]
    if not 0<n<100000 or 4+8*n>len(d): return None
    A=struct.unpack_from(f'<{2*n}I',d,4)
    for form,(offs,szs) in (('A',(A[:n],A[n:])),('B',(A[0::2],A[1::2]))):
        if offs[0]<4+8*n or offs[0]>4+8*n+0x100: continue
        last=0; ok=True
        for o,s in zip(offs,szs):
            if s==0: continue
            if o<last or o+s>len(d): ok=False; break
            last=o+s
        if ok: return form,list(offs),list(szs)
    return None
def xl_read(x):
    """XL table -> (types, header size, row size, rows). A string cell is the bytes from its offset up to the next string
    (the PS4 name forms contain NUL bytes), without the final NUL."""
    ncol=x[6]; nrow,rsz,hsz=struct.unpack_from('<HHI',x,8); types=list(x[0x10:0x10+ncol]); rows=[]; so=[]
    for r in range(nrow):
        q=hsz+r*rsz; row=[]
        for t in types:
            v=struct.unpack_from('<'+TFMT[t],x,q)[0]
            if t==0: so.append(hsz+v)
            row.append(v); q+=TSZ[t]
        rows.append(row)
    bound=sorted(set(so))+[len(x)]; nxt={a:bound[i+1] for i,a in enumerate(bound[:-1])}
    for row in rows:
        for c,t in enumerate(types):
            if t==0:
                s=hsz+row[c]; e=nxt[s]
                while e>s and x[e-1]==0 and x.find(b'\0',s,e-1)>=0 and False: e-=1
                v=x[s:e]
                # drop the terminator and any alignment padding after it
                end=len(v)
                while end>0 and v[end-1]==0: end-=1
                row[c]=(v[:end], len(v)-end)
    return types,hsz,rsz,rows
def xl_write(hdr,types,hsz,rsz,rows,tail=b''):
    rows_end=hsz+len(rows)*rsz; pool=bytearray(); rb=bytearray()
    for row in rows:
        for t,v in zip(types,row):
            if t==0:
                s,nz=v; o=rows_end-hsz+len(pool); pool+=s+b'\0'*nz; rb+=struct.pack('<I',o)
            else: rb+=struct.pack('<'+TFMT[t],v)
    out=bytearray(bytes(hdr)+rb+pool+tail); struct.pack_into('<H',out,4,len(out)&0xffff); return bytes(out)
def enc_of(arch): return 'cp932' if arch=='dqh1' else 'utf-8'
def s_dec(b,enc):
    """bytes -> JSON value: readable text when it round-trips, otherwise {"hex": ...}"""
    try:
        s=b.decode(enc)
        if s.encode(enc)==b: return s
    except Exception: pass
    return {'hex':b.hex()}
def s_enc(v,enc): return bytes.fromhex(v['hex']) if isinstance(v,dict) else v.encode(enc)
def bytepatch(a,b):
    """same-size binary tables (subtitle display times): list of [offset, hex]"""
    out=[]; i=0
    while i<len(b):
        if a[i]!=b[i]:
            j=i
            while j<len(b) and (a[j]!=b[j] or (j+1<len(b) and a[j+1]!=b[j+1])): j+=1
            out.append([i,b[i:j].hex()]); i=j
        else: i+=1
    return out
def make_entry(arch,e,orig,new):
    """description of one changed text entry (used by the build tools, not by the installer)"""
    import hashlib
    enc=enc_of(arch); co=container(orig); cn=container(new); assert co and cn and co[0]==cn[0] and len(co[1])==len(cn[1])
    subs={}
    for i,(oo,os_,no,ns) in enumerate(zip(co[1],co[2],cn[1],cn[2])):
        a=orig[oo:oo+os_]; b=new[no:no+ns]
        if a==b: continue
        if a[:4]==b'XL\x13\x00' and b[:4]==b'XL\x13\x00':
            ta,ha,ra,rowa=xl_read(a); tb,hb,rb,rowb=xl_read(b)
            assert (ta,ha,ra,len(rowa))==(tb,hb,rb,len(rowb)),(arch,e,i)
            d={'cells':[],'nums':[]}
            hd=bytearray(b[:hb]); hd[4:6]=a[4:6]
            if bytes(hd)!=a[:ha]: d['hdr']=b[:hb].hex()
            for r,(x,y) in enumerate(zip(rowa,rowb)):
                for c,(u,v) in enumerate(zip(x,y)):
                    if u==v: continue
                    if tb[c]==0:
                        cell=[r,c,s_dec(v[0],enc)]
                        if v[1]!=1: cell.append(v[1])
                        d['cells'].append(cell)
                    else: d['nums'].append([r,c,v])
            subs[str(i)]=d
        else:
            assert len(a)==len(b),(arch,e,i); subs[str(i)]={'bytes':bytepatch(a,b)}
    return {'arch':arch,'entry':e,'orig_sha256':hashlib.sha256(orig).hexdigest(),'sha256':hashlib.sha256(new).hexdigest(),
            'size':len(new),'layout':[cn[1],cn[2]],'subs':subs}
def apply_entry(d,orig):
    """English entry from the user's Japanese entry and its table"""
    enc=enc_of(d['arch']); form,oo,os_=container(orig); subs=[orig[o:o+s] for o,s in zip(oo,os_)]
    for k,sd in d['subs'].items():
        i=int(k); a=subs[i]
        if 'bytes' in sd:
            b=bytearray(a)
            for off,hx in sd['bytes']: h=bytes.fromhex(hx); b[off:off+len(h)]=h
            subs[i]=bytes(b); continue
        t,h,rs,rows=xl_read(a)
        for c in sd['cells']:
            rows[c[0]][c[1]]=(s_enc(c[2],enc), c[3] if len(c)>3 else 1)
        for r,c,v in sd['nums']: rows[r][c]=v
        hdr=bytes.fromhex(sd['hdr']) if 'hdr' in sd else a[:h]
        subs[i]=xl_write(hdr,t,h,rs,rows)
    noffs,nszs=d['layout']; n=len(subs); out=bytearray(d['size'])
    struct.pack_into('<I',out,0,n)
    for j,(o,s) in enumerate(zip(noffs,nszs)):
        if form=='A': struct.pack_into('<II',out,4+4*j,o,0); struct.pack_into('<I',out,4+4*n+4*j,s)
        else: struct.pack_into('<II',out,4+8*j,o,s)
    if form=='A':
        for j,o in enumerate(noffs): struct.pack_into('<I',out,4+4*j,o)
    for o,s,b in zip(noffs,nszs,subs):
        assert len(b)==s,'size'; out[o:o+s]=b
    return bytes(out)
