import sys,capstone,struct
M=open('/tmp/w/pt/main_upd.bin','rb').read()
C=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM); C.skipdata=True
def dis(a,b):
    for i in C.disasm(M[a:b],a): print(hex(i.address)[2:],i.mnemonic,i.op_str)
def fstart(a):
    # function start: search back for ret/b followed by prologue
    p=a&~3
    while p>0:
        w=struct.unpack_from('<I',M,p)[0]
        if (w&0xffc07fff)==0xa9807bfd or (w&0xff8003ff)==0xd10003ff and struct.unpack_from('<I',M,p-4)[0] in(0xd65f03c0,0) or (struct.unpack_from('<I',M,p-4)[0]==0xd65f03c0): return p
        p-=4
def callers(t):
    import numpy as np
    a=np.frombuffer(M[:0xdc2440],dtype='<u4').astype(np.int64); m=((a>>26)==0x25)|((a>>26)==5); i=np.where(m)[0]; o=a[i]&0x3ffffff; o=np.where(o&0x2000000,o-0x4000000,o)
    return [hex(int(x)*4) for x in i[(i+o)*4==t]]
if __name__=='__main__':
    if sys.argv[1]=='c': print(callers(int(sys.argv[2],16)))
    elif sys.argv[1]=='f': 
        s=fstart(int(sys.argv[2],16)); print('start',hex(s),callers(s))
    else: dis(int(sys.argv[1],16),int(sys.argv[2],16))
