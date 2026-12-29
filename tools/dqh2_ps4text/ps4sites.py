import pickle,re,struct,bisect
from feat import pi,pidx,pf,D2,PS,SW,sw,si
f2=lambda u: struct.unpack('<f',struct.pack('<I',u&0xffffffff))[0]
def ripval(i):
    a,m,o=pi[i]; mm=re.search(r'rip ([+-]) (0x[0-9a-f]+)\]',o)
    if not mm: return None
    t=pi[i+1][0]+(int(mm.group(2),16) if mm.group(1)=='+' else -int(mm.group(2),16))
    try: return round(f2(D2.u32(t)),3)
    except: return None
def trace(i,reg,lo,depth=0):
    """describe value of xmm/gpr reg before index i"""
    out=[]; j=i-1
    while j>lo and depth<7:
        a,m,o=pi[j]; ops=[x.strip() for x in o.split(',')]
        if m=='call' and reg in('eax','rax','al'): return ['call '+o]
        if ops and ops[0]==reg and m not in('cmp','test','vucomiss'):
            v=ripval(j); s=m+' '+', '.join(ops[1:])+(f' ;={v}' if v is not None else '')
            mm=re.match(r'0x[0-9a-f]+$',ops[-1])
            if m=='mov' and mm: 
                u=int(ops[-1],16); return out+[f'imm {round(f2(u),2) if u>0x30000000 else u}']
            out.append(s)
            srcs=[x for x in ops[1:] if re.match(r'(xmm\d+|e[a-d]x|r\d+d?|e[sd]i|r[a-d]x)$',x)]
            nxt=[x for x in srcs if x!=reg]
            if 'xor' in m and len(srcs)==2 and srcs[0]==srcs[1]: return out[:-1]+['0']
            if nxt: reg=nxt[0]
            elif reg not in srcs: return out
            depth+=1
        j-=1
    return out
FL=[0x8b1640,0x8d72f0,0x8ef850,0x8f3d20,0x8f6560,0x8f7180,0x8fa260,0x8fb2e0,0x907d60,0x91eee0,0x944450,0x949e60,0x98c4f0,0x994970,0x9a0250,0x9a5a10,0x9a6ae0,0x9a9e80,0x9ac920,0x9b3750,0x9c8ea0,0x9d20f0,0x9d49a0,0x9d6460,0x9fcf40,0xa2ad30,0xa44ee0,0xa4c910,0xa784a0,0xa8afe0,0xa901c0,0xb219f0,0xb221c0,0xb35f70,0xb38d00,0xb3a150]
al={p:(a,s) for a,p,s in pickle.load(open('align.pkl','rb'))}
caps={r[0]:r for r in pickle.load(open('caps.pkl','rb'))}
allB=[(i,pi[i][0]) for i in range(len(pi)) if pi[i][1]=='call' and pi[i][2]=='0x8a8970']
def info(ca):
    i=pidx[ca]; lo=i-260; d={}
    prev=max([k for k,a in allB if k<i],default=0); 
    for name,off in (('flag','0x28914]'),('width','0x288f4]'),('align','0x28910]'),('spc','0x288f0]'),('capz','0x28923]')):
        for j in range(i-1,max(prev,i-400),-1):
            a,m,o=pi[j]
            if off in o and o.split(',')[0].endswith(off):
                src=o.split(', ')[-1]
                if re.match(r'(0x[0-9a-f]+|\d+)$',src):
                    u=int(src,0); d[name]=round(f2(u),2) if u>0x30000000 else u
                else: d[name]=trace(j,src,j-60)
                break
    d['cap']=trace(i,'ecx',i-80); d['lines']=trace(i,'xmm1',i-60)
    return d
if __name__=='__main__':
    for f in FL:
        e=pf[bisect.bisect_right(pf,f)]
        cs_=[a for i,a in allB if f<=a<e] or [a for i,a in allB if f<=a<f+0x1800][:3]
        s=al.get(f); print('\nPS4',hex(f),'<->',hex(s[0]) if s else None, 'SW calls',[(hex(a),caps[a][3][:2]) for a,k,o in SW[s[0]] if k=='B'] if s else '')
        for a in cs_:
            d=info(a)
            if d.get('flag')==1: print('  ',hex(a),{k:v for k,v in d.items() if k!='flag'})
            else: print('  ',hex(a),'unflagged cap',d['cap'])
