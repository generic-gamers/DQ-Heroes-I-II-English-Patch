# SPDX-License-Identifier: GPL-3.0-or-later
"""Koei Tecmo wave banks as used by DQ Heroes I-II (layout as documented in vgmstream's kwb.c).

LINKDATA entry: u32 header size (0x10), WBH offset, WBH size, WBD offset, WBD size; then WBH and WBD.
WBH: '_HBW' '0000' u32 size, then the bank type at 0x0c:
  KWBN (Switch, DSP-ADPCM): u16 sounds at +6, u32 sound offsets at +0x18 (0 = none). A sound has u16 version,
    u8 subsound count at +3, u16 subsound table start/size at +0x2c/+0x2e (version >= 0xc000). A subsound has
    u16 rate, u8 codec (0x90 = DSP), u8 channels, u32 samples at +0x0c, u32 data offset +0x10, u32 size +0x14,
    and a standard 0x60-byte DSP header at +0x4c.
  K4HD (PS4, ATRAC9): PPVA table (u16 offset at +0x18), entries of 0x1c bytes: data offset, rate, size, ...
WBD: '_DBW' '0000' u32 size, then the stream data; offsets are relative to WBD + 0x0c."""
import struct
def split(entry):
    o1,s1,o2,s2=struct.unpack_from('<IIII',entry,0)
    assert entry[o1:o1+4]==b'_HBW' and entry[o2:o2+4]==b'_DBW', 'not a wave bank entry'
    return entry[o1:o1+s1], entry[o2:o2+s2], (o1,s1,o2,s2)
def streams(wbh):
    """list of dicts (sound, sub, hdr = offset of the subsound record in the WBH, samples, off, size, rate, codec)"""
    t=wbh[0xc:0x10]; out=[]
    if t==b'KWBN' or t==b'KWB2':
        k=0xc; n=struct.unpack_from('<H',wbh,k+6)[0]
        for i in range(n):
            so=struct.unpack_from('<I',wbh,k+0x18+4*i)[0]
            if not so: continue
            so+=k; ver=struct.unpack_from('<H',wbh,so)[0]; nsub=wbh[so+3]
            if ver<0xc000: st,sz=0x2c,0x48
            else: st,sz=struct.unpack_from('<HH',wbh,so+0x2c)
            for j in range(nsub):
                h=so+st+j*sz
                rate,codec,ch=struct.unpack_from('<HBB',wbh,h)
                ns,off,size=struct.unpack_from('<III',wbh,h+0xc)
                out.append(dict(sound=i,sub=j,hdr=h,rate=rate,codec=codec,ch=ch,samples=ns,off=off,size=size))
    elif t==b'K4HD':
        k=0xc; pp=struct.unpack_from('<H',wbh,k+0x18)[0]+k; es=struct.unpack_from('<I',wbh,pp+8)[0]
        n=struct.unpack_from('<I',wbh,pp+0x14)[0]+1
        for i in range(n):
            h=pp+0x20+i*es; off,rate,size=struct.unpack_from('<III',wbh,h)
            out.append(dict(sound=i,sub=0,hdr=h,rate=rate,codec='at9',ch=1,samples=None,off=off,size=size))
    else: raise ValueError(t)
    return out
def _nibbles(n): q,r=divmod(n,14); return 16*q+(r+2 if r else 0)
def rebuild_kwbn(entry, new, encode):
    """entry: Switch wave-bank LINKDATA entry (KWBN, DSP). new: {stream index: int16 PCM}.
    encode(pcm) -> (16 coefficients as bytes, DSP frame data). Returns the new entry; streams not in `new` keep
    their original data. Subsounds that share one block of data (same offset) keep sharing it. Data is laid out in
    the original order, 0x40-aligned, as in the Switch banks."""
    wbh,wbd,_=split(entry); wbh=bytearray(wbh); S=streams(bytes(wbh))
    assert all(s['codec']==0x90 and s['ch']==1 for s in S), 'mono DSP banks only'
    groups={}
    for k,s in enumerate(S): groups.setdefault(s['off'],[]).append(k)
    blocks={}
    for off,ks in groups.items():
        rep=[k for k in ks if k in new]
        if rep:
            pcm=new[rep[0]]; coefs,frames=encode(pcm); n=len(pcm); nb=_nibbles(n); size=(nb+1)//2
            frames=frames[:size]+bytes(max(0,size-len(frames)))
            for k in ks:
                h=S[k]['hdr']; struct.pack_into('<III',wbh,h+0x0c,n,0,size)
                d=h+0x4c; struct.pack_into('<IIIHHIII',wbh,d,n,nb,S[k]['rate'],0,0,2,nb-1,2)
                wbh[d+0x1c:d+0x3c]=coefs; wbh[d+0x3c:d+0x60]=bytes(0x24)
            blocks[off]=frames
        else:
            blocks[off]=wbd[0xc+off:0xc+off+max(S[k]['size'] for k in ks)]
    body=bytearray()
    for off in sorted(groups):
        new_off=len(body); body+=blocks[off]; body+=bytes((-len(body))%0x40)
        for k in groups[off]: struct.pack_into('<I',wbh,S[k]['hdr']+0x10,new_off)
    nwbd=bytearray(b'_DBW0000')+struct.pack('<I',12+len(body))+body
    return struct.pack('<IIII',0x10,len(wbh),0x10+len(wbh),len(nwbd))+bytes(wbh)+bytes(nwbd)
def k4hd_programs(wbh):
    """PS4 K4HD bank: {program slot: [wave index of each tone]} (PPPG -> PPTN -> PPVA)."""
    k=0xc; pg,tn,va=struct.unpack_from('<III',wbh,k+0x10)
    te=struct.unpack_from('<I',wbh,k+tn+8)[0]; tcount=struct.unpack_from('<I',wbh,k+tn+0x14)[0]+1
    waves=[struct.unpack_from('<I',wbh,k+tn+0x20+t*te)[0] for t in range(tcount)]
    offs=[]; p=k+pg+0x20; first=None
    while True:
        o=struct.unpack_from('<I',wbh,p)[0]
        if o!=0xffffffff: first=o if first is None else min(first,o)
        if first is not None and p>=k+first: break
        offs.append(o); p+=4
        if p>=k+tn: break
    out={}
    for slot,o in enumerate(offs):
        if o==0xffffffff: continue
        n=struct.unpack_from('<I',wbh,k+o)[0]
        tones=struct.unpack_from(f'<{n}I',wbh,k+o+0x4c)
        out[slot]=[waves[t] if t<len(waves) else None for t in tones]
    return out
