# SPDX-License-Identifier: GPL-3.0-or-later
import struct
TSZ={0:4,1:4,2:2,3:1,4:4,5:2,6:4,7:4,8:2,9:1}
TFMT={0:'I',1:'i',2:'H',3:'B',4:'I',5:"h",6:'I',7:'f',8:'h',9:'b'}
def parse(x, enc='utf-8'):
    assert x[:4]==b'XL\x13\x00'
    ncol=x[6]; nrow,rsz,hsz=struct.unpack_from('<HHI',x,8)
    types=list(x[0x10:0x10+ncol])
    if sum(TSZ.get(t,4) for t in types)!=rsz: raise ValueError(('rowsize',types,rsz))
    rows=[]; p=hsz
    for r in range(nrow):
        row=[]; q=p
        for t in types:
            v=struct.unpack_from('<'+TFMT[t],x,q)[0]; q+=TSZ[t]
            if t==0:
                s=hsz+v; e=x.index(b'\0',s); v=x[s:e].decode(enc,'replace')
            row.append(v)
        rows.append(row); p+=rsz
    return types,rows
def find_all(d):
    out=[];p=0
    while True:
        p=d.find(b'XL\x13\x00',p)
        if p<0: return out
        out.append(p); p+=4
