# SPDX-License-Identifier: GPL-3.0-or-later
import numpy as np
def bc3_white_block(alpha16):
    """alpha16: 16 alpha values (row-major 4x4). Colour is white."""
    a=np.asarray(alpha16,dtype=np.int32); hi,lo=int(a.max()),int(a.min())
    if hi==lo:
        idx=np.zeros(16,np.int64); a0=a1=hi
    else:
        a0,a1=hi,lo
        pal=[a0,a1]+[((7-i)*a0+i*a1)//7 for i in range(1,7)]
        pal=np.array(pal); idx=np.abs(a[:,None]-pal[None,:]).argmin(1)
    bits=0
    for i,v in enumerate(idx): bits|=int(v)<<(3*i)
    return bytes([a0,a1])+bits.to_bytes(6,'little')+b'\xff\xff\xff\xff'+b'\x00\x00\x00\x00'
def encode_band(rgba, x0,y0,x1,y1, data, tex_w):
    """Re-encode BC3 blocks covering [x0,x1)x[y0,y1) from rgba (full image array) into data (bytearray, linear blocks)."""
    bw=tex_w//4
    for by in range(y0//4,(y1+3)//4):
        for bx in range(x0//4,(x1+3)//4):
            blk=rgba[by*4:by*4+4,bx*4:bx*4+4,3].reshape(-1)
            data[(by*bw+bx)*16:(by*bw+bx)*16+16]=bc3_white_block(blk)
