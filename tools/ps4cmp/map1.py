import sys; sys.path.insert(0,'/tmp/w/sub'); from desc import *
import pickle,bisect
P=[x for x in pickle.load(open('/tmp/w/sub/ps41calls.pkl','rb')) if x[3] not in(None,'0','0x7f','0x80')]
f32=lambda v: struct.unpack('<f',struct.pack('<I',v&0xffffffff))[0]
S=[]
B=sorted(calls(0x158db4)); 
for k,x in enumerate(B):
    fs=int(fstart(x).split()[1],16); a=max(fs,x-130*4,(B[k-1]+4) if k else 0)
    reg={}; c=[]; cap=None
    for i in C.disasm(img[a:x],a):
        o=i.op_str
        if i.mnemonic=='adrp': r,v=o.split(', '); reg[r]=int(v[1:],16)
        elif i.mnemonic=='ldr' and o[0]=='s' and '#' in o:
            m=o.split(', ',1)[1].strip('[]').split(', ')
            if len(m)>1 and 0x1000000<=reg.get(m[0],0)<0x1100000: c.append(round(flt(reg[m[0]]+int(m[1][1:],16)),2))
        elif i.mnemonic=='fmov' and '#' in o: c.append(round(float(o.split('#')[1]),2))
        elif i.mnemonic in('mov','movk') and '#0x4' in o:
            v=int(o.split('#')[1].split(',')[0],16)
            if 'lsl #16' in o: v<<=16
            if v>0xffffffff: 
                c.append(round(f32(v>>32),2)); v&=0xffffffff
            if 0x40000000<=v<0x45000000: c.append(round(f32(v),2))
        if i.mnemonic in('mov','orr') and o.startswith('w3,'): cap=o[4:]
    S.append((fs,x,cap,c))
pickle.dump(S,open('/tmp/w/sub/sw1calls.pkl','wb'))
for p in P:
    key=[v for v in p[5] if v not in(28.0,32.0,23.0,15.0,321.0,385.0,0.0,1920.0,0.5,20.0,24.0,16.0,8.0,2.2)][-4:]
    sc=sorted(((sum(v in s[3] for v in set(key)),s) for s in S),key=lambda t:-t[0])[:4]
    print(hex(p[0]),hex(p[1]),'W',p[2],'cap',p[4],'key',key,'fn',P and '')
    for n,s in sc:
        if n and n>=min(2,len(set(key))): print('      ',n,hex(s[0]),hex(s[1]),'cap',s[2],s[3][-12:])
