from emu import *
import pickle,re,time,random
e=Emu(build17.final()); S=pickle.load(open('/tmp/w/softS.pkl','rb')); W0=build17.SYM['wrapfit']
def fit(t,W,L,size=30.0):
    SC=0x31091000; e.mu.mem_write(SC,struct.pack('<ff',size,size)); B=0x31092000; b=t.replace('\\e','\x1b').encode(); 
    if len(b)>0x4f0: return None
    e.mu.mem_write(B,b+b'\0'); e.setup(size=size)
    e.call(W0,[STATE,B,SC,L],f0=W); r=struct.unpack('<f',struct.pack('<I',e.mu.reg_read(UC_ARM64_REG_S0)))[0]
    return bytes(e.mu.mem_read(B,len(b))).decode(),r
def width(t,size=30.0):
    e.mu.mem_write(0x31093000,t.encode()+b'\0'); e.call(0x8b5e4c,[STATE,0x31093000,0x31091000,0x31090000,0]); return e.rf(0x31090000)
random.seed(1); t0=time.time(); N=0; bad=0; ch=0; mr=1; sizes=[(820,2),(820,3),(1000,3),(450,4),(330,2)]
smp=random.sample(S,1200)
for id_,ent,t,g in smp:
    W,L=random.choice(sizes); o=fit(t,W,L)
    if not o: continue
    N+=1; out,r=o; src=t.replace('\\e','\x1b')
    if re.sub(r'\s','',out)!=re.sub(r'\s','',src) or len(out)!=len(src): bad+=1; print('TEXT CHANGED',id_)
    lines=out.split('\n'); 
    if r<1 or out!=src:
        ch+=1; mr=min(mr,r)
        for l in lines:
            if width(l.rstrip())*r>W+1.6 and ' ' in l.strip(): bad+=1; print('too wide',id_,W,r,repr(l))
        if len(lines)>L and r>0.21: bad+=1; print('too many lines',id_,len(lines),L,r)
print('strings',N,'re-flowed',ch,'bad',bad,'smallest letter width',round(mr,3),'sec',round(time.time()-t0))
