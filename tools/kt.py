# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import struct, zlib
CHUNK=0x80000
def kt_compress(data, level=9, chunk=CHUNK):
    CHUNK=chunk   # sub-entries inside containers use 0x40000
    n=max(1,(len(data)+CHUNK-1)//CHUNK)
    parts=[]
    for i in range(n):
        raw=data[i*CHUNK:(i+1)*CHUNK]
        z=zlib.compress(raw,level)
        if 4+len(z)>=len(raw): parts.append(raw)
        else: parts.append(struct.pack('<I',len(z))+z)
    hdr=struct.pack('<III',CHUNK,n,len(data))+b''.join(struct.pack('<I',len(p)) for p in parts)
    out=bytearray(hdr)
    for p in parts:
        while len(out)%0x80: out+=b'\0'
        out+=p
    while len(out)%0x80: out+=b'\0'
    return bytes(out)
