import pickle,re,bisect,struct
from ps41 import T
I=pickle.load(open('/tmp/w/d1ps4_ins.pkl','rb')); A=[x[0] for x in I]
def sizes(calls,lo):
    R={};X={};Z={};cur=None;out={}
    i=bisect.bisect_left(A,lo); end=max(calls)
    while A[i]<=end:
        a,s,m,o=I[i]; i+=1; p=o.split(', ')
        if m=='lea' and 'rbp -' in o: R[p[0]]='S'+p[1]
        elif m=='mov' and len(p)==2 and p[0] in('rdi','rsi','rdx','rbx','r12','r13','r14','r15'): R[p[0]]=R.get(p[1]) if p[1] in R else None
        elif m=='vmovss' and p[0].startswith('xmm'):
            mm=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
            if mm:
                t=a+s+int(mm.group(2),16)*(1 if mm.group(1)=='+' else -1); X[p[0]]=struct.unpack('<f',T[t:t+4])[0]
            else: X[p[0]]=None
        elif m=='mov' and re.match(r'(dword|qword) ptr \[rbp - 0x[0-9a-f]+\], 0x4',o):
            k='S['+p[0].split('[')[1]; Z[k]=struct.unpack('<f',struct.pack('<I',int(p[1],16)&0xffffffff))[0]
        elif m=='call':
            t=p[0]
            if t=='0x1a0510': Z[R.get('rdi')]=X.get('xmm0')
            elif t=='0x195bc0': cur=(R.get('rdx'),Z.get(R.get('rdx')))
            if a in calls: out[a]=cur
    return out
if __name__=='__main__':
    for r in pickle.load(open('/tmp/w/d1ps4_wrapw.pkl','rb')):
        if r[2]: print(hex(r[0]),r[3],r[4],{hex(k):v for k,v in sizes(set(r[2]),r[0]).items()})
