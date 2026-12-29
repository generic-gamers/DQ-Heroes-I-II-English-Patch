import sys; sys.path.insert(0,'/tmp/w/sub'); from fd import *
import struct
def flt(a): return struct.unpack_from('<f',img,a)[0]
def near(x,n=70):
    """builder calls after x with text from that call, constants set in between"""
    reg={}; out=[]
    for i in C.disasm(img[x+4:x+4+n*4],x+4):
        o=i.op_str
        if i.mnemonic=='adrp': r,v=o.split(', '); reg[r]=int(v[1:],16)
        elif i.mnemonic=='ldr' and o[0]=='s' and '#' in o:
            r,m=o.split(', ',1); b=m.strip('[]').split(', ')
            if len(b)>1 and reg.get(b[0],0)>=0x1000000: out.append((r,round(flt(reg[b[0]]+int(b[1][1:],16)),1)))
        elif i.mnemonic=='mov' and '#0x4' in o and int(o.split('#')[1],16)>=0x40000000 and int(o.split('#')[1],16)<0x46000000: out.append((o.split(',')[0],round(struct.unpack('<f',struct.pack('<I',int(o.split('#')[1],16)))[0],1)))
        elif i.mnemonic=='mov' and o.startswith('w3,'): out.append(('cap',o))
        elif i.mnemonic=='bl': out.append(('CALL',o)); 
        if i.mnemonic=='bl' and o in('#0x158db4',): break
    return out
if __name__=='__main__':
    for t in [int(a,16) for a in sys.argv[1:]]:
        for x in calls(t): print(hex(t),'<-',hex(x),fstart(x)[6:16],near(x))
