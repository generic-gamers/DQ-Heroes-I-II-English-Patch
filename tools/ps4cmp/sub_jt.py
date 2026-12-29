import sys,struct; sys.path[:0]=['/tmp/w','/tmp/w/sub']; from ps4rel import *
d,segs,R=rels('II')
def off(v):
    for a,b,o,t in segs:
        if a<=v<b and t in(1,0x61000010): return o+v-a
i32=lambda v: struct.unpack_from('<i',d,off(v))[0]
def jt(b,n): return [hex(b+i32(b+4*i)) for i in range(n)]
if __name__=='__main__':
    print('E ops',jt(0x515485+0x75e78b,0x12))
    print('op8 regs',jt(0x5153f6+0x75e7fa,4)); print('gender op',jt(0x51542e+0x75e7d2,4))
    print('obj kinds',jt(0x515110+0x75ea34,0x1b)); print('type',jt(0x51512c+0x75ea84,16))
