# SPDX-License-Identifier: GPL-3.0-or-later
"""KTSS (Koei Tecmo Switch sound) with DSP-ADPCM, version 3 header as used by DQ Heroes I-II voice banks.
0x00 'KTSS', 0x04 file size, 0x20 codec (2 = DSP), 0x22 version 3, 0x24 data offset - 0x20, 0x29 channels,
0x2c rate, 0x30 samples, 0x40 standard DSP header (LE): samples, nibbles, rate, loop flag/format, loop start,
loop end, current address, 16 coefficients (0x5c), gain, ps, hist1, hist2 ...; data at 0xa0."""
import struct, subprocess, os, numpy as np
DSPENC=os.environ.get('DQH_DSPENC', os.path.join(os.path.dirname(os.path.abspath(__file__)),'dspenc'))
def info(b):
    assert b[:4]==b'KTSS' and b[0x20]==2, 'not a DSP KTSS'
    return dict(start=struct.unpack_from('<I',b,0x24)[0]+0x20, ch=b[0x29], rate=struct.unpack_from('<I',b,0x2c)[0],
                samples=struct.unpack_from('<I',b,0x30)[0], coefs=struct.unpack_from('<16h',b,0x5c))
def decode(b):
    h=info(b); n=h['samples']; c=h['coefs']; d=b[h['start']:]; out=np.zeros(n,np.int16); h1=h2=0; k=0
    for p in range(0,len(d),8):
        ps=d[p]; ci=(ps>>4)&7; sc=1<<(ps&15); c1,c2=c[2*ci],c[2*ci+1]
        for j in range(14):
            if k>=n: return out
            by=d[p+1+j//2]; nib=(by>>4) if j%2==0 else (by&15)
            if nib>=8: nib-=16
            v=((nib*sc)<<11)+1024+c1*h1+c2*h2; v>>=11; v=max(-32768,min(32767,v))
            out[k]=v; h2=h1; h1=v; k+=1
    return out
def nibbles(n): q,r=divmod(n,14); return 16*q+(r+2 if r else 0)
def encode(pcm, rate=48000, template=None):
    """pcm: int16 mono numpy array -> KTSS bytes (header copied from template when given)."""
    raw=subprocess.run([DSPENC],input=pcm.astype('<i2').tobytes(),capture_output=True,check=True).stdout
    coefs=raw[:32]; data=raw[32:]; n=len(pcm); nb=nibbles(n)
    h=bytearray(template[:0xa0]) if template else bytearray(0xa0)
    h[0:4]=b'KTSS'; h[0x20]=2; h[0x22]=3; h[0x23]=3; struct.pack_into('<I',h,0x24,0x80); h[0x28]=1; h[0x29]=1
    struct.pack_into('<IIII',h,0x2c,rate,n,0,0)
    struct.pack_into('<IIIHHIII',h,0x40,n,nb,rate,0,0,2,nb-1,2)
    h[0x5c:0x7c]=coefs; h[0x7c:0xa0]=bytes(0x24)   # gain/ps/history zero, as in the original banks
    struct.pack_into('<I',h,4,0xa0+len(data)); return bytes(h)+data
