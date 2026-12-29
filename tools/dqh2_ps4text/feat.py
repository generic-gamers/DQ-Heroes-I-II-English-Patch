import pickle,re,struct,bisect,collections,sys
sys.path.insert(0,'/tmp/w')
from ps4 import *
f2=lambda u: struct.unpack('<f',struct.pack('<I',u&0xffffffff))[0]
def plaus(u):
    if u in(0x3f800000,0x44f00000,0x41400000,0x3f000000,0x40000000): return False
    if u<0x3c000000 or u>0xc6000000: return False
    v=abs(f2(u)); return 0.05<v<6000 and abs(v*1000-round(v*1000))<0.02*max(1,v/50)
# --- switch
sw=pickle.load(open('sw_ins.pkl','rb')); si={a:i for i,(a,m,o) in enumerate(sw)}
main=open('pt/main_upd.bin','rb').read()
def lsyms():
    s=[]; 
    prev_end=True
    for i,(a,m,o) in enumerate(sw):
        if prev_end and a>=0x5f0000 and m not in('nop','udf','.byte'): s.append(a)
        prev_end = (m=='ret') or (m=='b' and False)
    return s
swf=[]
ret=True
callt=collections.Counter(o for a,m,o in sw if m=='bl')
tg=set(int(o[1:],16) for o in callt if o.startswith('#0x'))
swf=sorted(t for t in tg if 0x5f0000<=t<0xdc0000)
# add prologue-after-ret starts
for i in range(1,len(sw)):
    if sw[i-1][1]=='ret' and 0x5f0000<=sw[i][0]<0xdc0000: swf.append(sw[i][0])
swf=sorted(set(swf))
TXT={'#0x8af9dc':'B','#0x8c1080':'B','#0x8b5e4c':'M'}
SW=collections.OrderedDict()
for i,(a,m,o) in enumerate(sw):
    if m=='bl' and o in TXT:
        f=swf[bisect.bisect_right(swf,a)-1]; SW.setdefault(f,[]).append((a,TXT[o],o))
def swfeat(f):
    e=swf[bisect.bisect_right(swf,f)] if f!=swf[-1] else f+0x4000
    # merge inner tiny funcs: end at next bl target
    c=collections.Counter(); 
    for i in range(si[f],si.get(e,si[f]+4000)):
        a,m,o=sw[i]
        mm=re.search(r'^[wx]\d+, #(0x[0-9a-f]+|\d+)$',o)
        if m=='mov' and mm:
            v=int(mm.group(1),0)
            if m=='mov' and i+1<len(sw) and sw[i+1][1]=='movk' and sw[i+1][2].endswith('lsl #16')==False and sw[i+1][2].split(',')[0]==o.split(',')[0]:
                lo=int(sw[i+1][2].split('#')[1].split(',')[0],0); v=(v&0xffff0000)|lo
            if plaus(v): c[('f',round(f2(v),2))]+=1
            elif 200<v<0x700 : c[('i',v)]+=1
        mm=re.match(r's\d+, #(-?[0-9.]+)$',o)
        if m=='fmov' and mm:
            v=float(mm.group(1))
            if v not in(1.0,0.5,2.0,-1.0,12.0): c[('f',round(v,2))]+=1
        if m=='adrp':
            r,p=o.split(', #'); p=int(p,16)
            for (a2,m2,o2) in sw[i+1:i+10]:
                q=re.match(r's\d+, \[%s, #(0x[0-9a-f]+|\d+)\]'%r,o2)
                if m2=='ldr' and q:
                    b4=main[p+int(q.group(1),0):][:4]
                    if len(b4)<4: continue
                    u=struct.unpack("<I",b4)[0]
                    if plaus(u): c[('f',round(f2(u),2))]+=1
    return c
# --- ps4
pi=pickle.load(open('ps4_ins.pkl','rb')); pidx={a:i for i,(a,m,o) in enumerate(pi)}
pt=sorted(set(int(o,16) for a,m,o in pi if m=='call' and re.match(r'0x[0-9a-f]+$',o)))
data=D2.rd(0x400000,0xf533c4)
pf=set(t for t in pt if t in pidx)
for k in re.finditer(bytes.fromhex('554889e5'),data):
    if (k.start()&0xf)==0: pf.add(0x400000+k.start())
pf=sorted(pf)
PS=collections.OrderedDict()
for i,(a,m,o) in enumerate(pi):
    if m=='call' and o in('0x8a8970','0x8b0710','0x917b40'):
        f=pf[bisect.bisect_right(pf,a)-1]; PS.setdefault(f,[]).append((a,'B' if o=='0x8a8970' else 'M',o))
def psfeat(f):
    e=pf[bisect.bisect_right(pf,f)] if f!=pf[-1] else f+0x4000
    c=collections.Counter(); a0=pidx.get(f)
    for i in range(a0,len(pi)):
        a,m,o=pi[i]
        if a>=e: break
        mm=re.search(r', (0x[0-9a-f]+|\d+)$',o)
        if m=='mov' and mm:
            v=int(mm.group(1),0)
            if plaus(v): c[('f',round(f2(v),2))]+=1
            elif 200<v<0x700 and o.startswith('e'): c[('i',v)]+=1
        mm=re.search(r'dword ptr \[rip ([+-]) (0x[0-9a-f]+)\]',o)
        if mm and m[0]=='v':
            t=pi[i+1][0]+(int(mm.group(2),16) if mm.group(1)=='+' else -int(mm.group(2),16))
            try:
                u=D2.u32(t)
                if plaus(u): c[('f',round(f2(u),2))]+=1
            except Exception: pass
    return c
if __name__=='__main__':
    S=[(f,v,swfeat(f)) for f,v in SW.items()]; P=[(f,v,psfeat(f)) for f,v in PS.items()]
    pickle.dump((S,P),open('feat.pkl','wb'))
    print('switch text funcs',len(S),'ps4',len(P)); print([hex(x[0]) for x in S[:12]],[hex(x[0]) for x in P[:12]])
