import pickle,re,struct,bisect,capstone
import a64
from ps41 import T
img=open('/home/claude/w/pt/main_upd.bin','rb').read(); C=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM); C.skipdata=True
f=lambda a: struct.unpack_from('<f',img,a)[0] if a+4<=len(img) else 0
I=pickle.load(open('d1ps4_ins.pkl','rb')); A=[x[0] for x in I]; st=pickle.load(open('d1ps4_wrapfn.pkl','rb'))[0]
pairs=[(0x178bc4,0x174747),(0x17e028,0x17a6d7),(0x183924,0x17c453),(0x1886d0,0x17fa42),(0x196480,0x188eda),(0x196640,0x18935e),(0x1b167c,0x1aef08),(0x1bb860,0x1b45ba),(0x1bdf90,0x1b5b83),(0x1e6cf0,0x1d3478),(0x1fbaa0,0x1e5acf),(0x296de8,0x282f7b)]
def swl(c):
    s=a64.fstart(c); R={}; out=[]
    for i in C.disasm(img[s:c],s):
        o=i.op_str; p=o.split(', ')
        if i.mnemonic=='adrp': R[p[0]]=(int(p[1][1:],16),i.address)
        m=re.match(r'(s\d+), \[(x\d+), #(0x[0-9a-f]+)\]',o)
        if i.mnemonic=='ldr' and m and m.group(2) in R:
            v=f(R[m.group(2)][0]+int(m.group(3),16))
            if v in(48.,96.,40.,80.,144.): out.append((hex(i.address),m.group(1),m.group(2),hex(R[m.group(2)][1]),v))
    return s,out
def psl(c):
    g=st[bisect.bisect_right(st,c)-1]; k=bisect.bisect_left(A,g); out=[]
    while A[k]<c:
        a,s,m,o=I[k]; k+=1; q=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
        if m=='vaddss' and q: out.append(round(struct.unpack('<f',T[a+s+int(q.group(2),16)*(1 if q.group(1)=='+' else -1):][:4])[0],2))
    return g,out
if __name__=='__main__':
    for a,b in pairs:
        s,o=swl(a); g,q=psl(b); print(hex(a),'fn',hex(s),o,'\n      PS4',hex(b),q)
    for v in(44.,88.):
        p=struct.pack('<f',v); print(v,[hex(k) for k in range(0x1002000,0x1010000,4) if img[k:k+4]==p][:12])
