# SPDX-License-Identifier: GPL-3.0-or-later
import struct, zlib, os
def idx(path):
    b=open(path,'rb').read(); return [struct.unpack_from('<QQQQ',b,i) for i in range(0,len(b),32)]
def kt_decompress(d):
    # Koei Tecmo chunked zlib: u32 chunk_size, u32 n_chunks, u32 total, u32 sizes[n], then each chunk (u32 len + zlib) aligned 0x80
    cs,n,tot=struct.unpack_from('<III',d,0)
    sizes=struct.unpack_from(f'<{n}I',d,12); p=12+4*n; p=(p+127)&~127; out=bytearray()
    for s in sizes:
        raw=min(cs, tot-len(out))
        if s==raw: out+=d[p:p+s]
        else:
            l=struct.unpack_from('<I',d,p)[0]; out+=zlib.decompress(d[p+4:p+4+l])
        p+=s; p=(p+127)&~127
    return bytes(out)
def entry(binpath, e, f=None):
    off,size,csize,comp=e
    if size==0 and csize==0: return b''
    fh=f or open(binpath,'rb'); fh.seek(off); d=fh.read(csize if comp else size)
    return kt_decompress(d) if comp else d

def container(d):
    """Koei count-containers. Returns list of sub-bytes or None.
    variant A: n, off[n], size[n]   variant B: n, (off,size)[n]"""
    if len(d)<12: return None
    n=struct.unpack_from('<I',d)[0]
    if not 0<n<100000 or 4+8*n>len(d): return None
    A=struct.unpack_from(f'<{2*n}I',d,4)
    offA,szA=A[:n],A[n:]; offB,szB=A[0::2],A[1::2]
    def ok(offs,szs):
        if offs[0]<4+8*n or offs[0]>4+8*n+0x100: return False
        last=0
        for o,s in zip(offs,szs):
            if s==0: continue
            if o<last or o+s>len(d): return False
            last=o+s
        return True
    for offs,szs in ((offA,szA),(offB,szB)):
        if ok(offs,szs): return [d[o:o+s] for o,s in zip(offs,szs)]
    return None
