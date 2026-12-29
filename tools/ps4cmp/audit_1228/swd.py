import sys,struct,re; sys.path.insert(0,'/tmp/w/sub'); from fd import *
def f(a): return struct.unpack_from("<f",img,a)[0] if a+4<=len(img) else 0
def dump(a,b,flt=None):
    reg={}
    for i in C.disasm(img[a:b],a):
        o=i.op_str; v=''
        if i.mnemonic=='adrp': r,x=o.split(', '); reg[r]=int(x[1:],16)
        m=re.match(r'([sdq]\d+), \[(x\d+), #(0x[0-9a-f]+)\]',o)
        if i.mnemonic=='ldr' and m and m.group(2) in reg:
            t=reg[m.group(2)]+int(m.group(3),16); v=' ; %g %g'%(f(t),f(t+4))
        if i.mnemonic=='mov' and '#0x4' in o and len(o.split('#')[1])==10: v=' ; %g'%struct.unpack('<f',struct.pack('<I',int(o.split('#')[1],16)))[0]
        print(hex(i.address),i.mnemonic,o,v)
if __name__=='__main__': dump(int(sys.argv[1],16),int(sys.argv[2],16))
