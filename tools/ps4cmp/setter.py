import re,sys; sys.path.insert(0,'/tmp/w')
from capstone import *; from sites34 import SITES
cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM); im=open('/tmp/w/main32.bin','rb').read()
W=set(int(x,16)-4 for x in re.findall(r'S\((0x[0-9a-f]+)',open('/tmp/w/port/tab.c').read()))
def setter(a):
    for b in range(a-4,a-400,-4):
        i=next(cs.disasm(im[b:b+4],b),None)
        if i and (i.op_str.startswith(('s0,','v0.','d0,')) or i.mnemonic in('bl','blr')): return b,i.mnemonic+' '+i.op_str
if __name__=='__main__':
    for a,w in SITES.items(): print(hex(a),w,*setter(a)[1:],hex(setter(a)[0]),'WIN' if a in W else '')
