from setter import *
import struct
T={}
for a in range(0x8b0000,0xae4000,4):
    w=struct.unpack_from('<I',im,a)[0]; t=None
    if w>>26==5: d=w&0x3ffffff; t=a+4*(d-(d>>25<<26))
    elif w&0xff000010==0x54000000 or w&0x7e000000==0x34000000: d=(w>>5)&0x7ffff; t=a+4*(d-(d>>18<<19))
    elif w&0x7e000000==0x36000000: d=(w>>5)&0x3fff; t=a+4*(d-(d>>13<<14))
    if t: T.setdefault(t,[]).append(a)
for a in SITES:
    b=setter(a)[0]; bad=[]
    for x in range(b+4,a+4,4):
        i=next(cs.disasm(im[x:x+4],x),None)
        if x in T: bad.append(('target',hex(x),[hex(q) for q in T[x]]))
        if x<a and i and (re.search(r'\b[sdqv]0\b',i.op_str) or i.mnemonic in('b','ret') or i.mnemonic[:2] in('b.','cb','tb')): bad.append((hex(x),i.mnemonic,i.op_str))
    if bad: print(hex(a),hex(b),bad)
print('checked',len(SITES))
