from rl import *
import numpy as np
P4={}
for k,(a,s,m,o) in enumerate(I):
    if m=='vaddss' and 0x150000<a<0x2d0000:
        q=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
        if q:
            v=struct.unpack('<f',T[a+s+int(q.group(2),16)*(1 if q.group(1)=='+' else -1):][:4])[0]
            if v in(36.,72.,44.,88.,132.): P4.setdefault(st[bisect.bisect_right(st,a)-1],[]).append((hex(a),v))
print('PS4'); 
for g,x in P4.items():
    if {44.,88.}<={v for _,v in x} or {36.,72.}<={v for _,v in x}: print(hex(g),x)
S4={};R={}
for i in C.disasm(img[0x150000:0x2c0000],0x150000):
    o=i.op_str
    if i.mnemonic=='adrp': p=o.split(', '); R[p[0]]=int(p[1][1:],16)
    m=re.match(r'(s\d+), \[(x\d+), #(0x[0-9a-f]+)\]',o)
    if i.mnemonic=='ldr' and m and m.group(2) in R:
        v=f(R[m.group(2)]+int(m.group(3),16))
        if v in(48.,96.,144.,40.,80.): S4.setdefault(a64.fstart(i.address),[]).append((hex(i.address),v))
print('SW')
for g,x in S4.items():
    if {48.,96.}<={v for _,v in x} or {40.,80.}<={v for _,v in x}: print(hex(g),x)
