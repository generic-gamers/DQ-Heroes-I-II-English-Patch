"""Runs the compiled routine in a CPU emulator with the built text tables and compares it with name_forms.render().
Usage: test_namefmt.py <build folder> <namefmt.bin folder> <full|quick>   (uses the work copy pf.py: program image and import stubs)"""
import sys,struct,pickle,random,re,collections,itertools
sys.path[:0]=['/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/namefmt','/tmp/w/sub','/tmp/w','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools']; sys.dont_write_bytecode=True
import pf, keystone, name_forms as NF
from textbuild import to_game,xl_parse,container_parse
from unicorn.arm64_const import *
BUILD,NBIN,MODE=sys.argv[1:4]; ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN)
OLD=open('/tmp/w/sub/main26.bin','rb').read(); img=bytearray(OLD); nb=open(NBIN+'/namefmt.bin','rb').read(); assert len(nb)<=0x152f2c-0x151e7c
import subprocess
SYM={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output(['llvm-nm',NBIN+'/namefmt.elf']).decode().splitlines()}
img[0x151e7c:0x152f2c]=nb+b'\0'*(0x10b0-len(nb))
img[0x14d3d0:0x14d98c]=b'\0'*0x5bc                                   # freed: anything still using it would crash the test
img[0x14d3d0:0x14d3d4]=bytes(ks.asm(f'b #{SYM["print1"]}',0x14d3d0)[0]); img[0x8a4c4c:0x8a4c50]=bytes(ks.asm(f'b #{SYM["entry2"]}',0x8a4c4c)[0])
import records
IMG2=bytearray(OLD)
for a,old,new in records.records(NBIN):
    assert old is None or bytes(OLD[a:a+len(old)])==old,hex(a); IMG2[a:a+len(new)]=new
assert IMG2[0x14d3d0:0x14d3d4]==img[0x14d3d0:0x14d3d4]; IMG2[0x14d3d4:0x14d98c]=b'\0'*(0x14d98c-0x14d3d4)
pf.img=bytes(IMG2); m=pf.mk(); pf.img=OLD; mo=pf.mk()
T=pickle.load(open(BUILD+'/text_entries.pkl','rb')); C=pickle.load(open(BUILD+'/../cache/entries.pkl','rb'))
m.mem_map(0x50000000,0x1000000); p=0x50010000
for g,cell,obj,off in (('/dqh1/',0x183d700,0x50000000,lambda e:0x38),('/dqh2/',0x183ed58,0x50001000,lambda e:2288+16*(e-3))):
    m.mem_write(cell,struct.pack('<Q',obj))
    for e in ([3] if g=='/dqh1/' else range(3,20)):
        d=T.get((g,e),C[g].get(e)); o,s=container_parse(d)[0]; m.mem_write(p,d[o:o+s]); m.mem_write(obj+off(e)+8,struct.pack('<Q',p)); p+=(s+15)&~15
FN={'/dqh1/':0x14d98c,'/dqh2/':0x8a520c}; ENC={'/dqh1/':'cp932','/dqh2/':'utf-8'}
import json; W=json.load(open(BUILD+'/ascii_widths.json'))['dqh1']; m.mem_write(0x50f00000,struct.pack('<192f',*W)); m.mem_write(0x183c218,struct.pack('<Q',0x50f00000))   # letter widths: 192 entries since build 36
F={g:NF.load_forms(g) for g in FN}; random.seed(5); n=bad=0; mx=(0,)
MSG=pickle.load(open(BUILD+'/name_messages.pkl','rb'))
# names that are really in the game's lists (with their hidden forms)
HAVE={g:set() for g in FN}
for g in FN:
    for e in ([3] if g=='/dqh1/' else range(3,20)):
        d=T.get((g,e),C[g].get(e)); o,s=container_parse(d)[0]; x=d[o:o+s]; nr,rs,hs=struct.unpack_from('<HHI',x,8)
        for i in range(nr):
            a=hs+struct.unpack_from('<I',x,hs+i*rs)[0]; z=x.index(b'\0',a)
            if x[z+1:z+2]==b'\x01': HAVE[g].add(x[a:z].lower())
# the controlled character: party slot 2 -> unit 700 -> name id
m.mem_map(0x60000000,0x400000); UN=0x60000000; PA=0x603f0000
m.mem_write(struct.unpack('<Q',m.mem_read(0x183e980,8))[0] or 0x60300000,struct.pack('<Q',UN)); m.mem_write(struct.unpack('<Q',m.mem_read(0x18372f8,8))[0] or 0x60300010,struct.pack('<Q',PA))
if not struct.unpack('<Q',m.mem_read(0x183e980,8))[0]: m.mem_write(0x183e980,struct.pack('<Q',0x60300000))
if not struct.unpack('<Q',m.mem_read(0x18372f8,8))[0]: m.mem_write(0x18372f8,struct.pack('<Q',0x60300010))
m.mem_write(PA+0x2550,struct.pack('<i',2)); m.mem_write(UN+0x2b57f4+8,struct.pack('<I',700))
def control(i): m.mem_write(UN+0x1af40+700*0x310+0x10,struct.pack('<hBB',i,0,2))
ST=0x60340000; m.mem_write(0x60300020,struct.pack('<Q',ST)); m.mem_write(0x183a008,struct.pack('<Q',0x60300020))
def hero(h): m.mem_write(ST+0x27fac,bytes([h]))
CH={0:('Lazarel',0),1:('Teresa',1),4:('Alena',1),5:('Kiryl',0),7:('Meena',1),9:('Carver',0),23:('Ragnar',0)}
def dec(b,enc): return b.decode(enc).replace('\x1b','\\e')
for tt,g,e,tno,ri,ci,b,A,sw,cap in MSG:
    names=[k['plain'] for k in F[g].values() if to_game(k['plain'],ENC[g]).lower() in HAVE[g]]
    if MODE!='full' : names=random.sample(names,12)
    names=names+['Zzz','ab']; ns=A.count('s'); nn=len(A)-ns; msg='\x02!'+dec(b[2:],ENC[g]); lim=(b[1]-0x21)*10
    if not A:
        for (i,c),h in itertools.product(CH.items(),(0,1)):
            control(i); hero(h); r=pf.run(m,FN[g],b,[],size=512); w=to_game(NF.render(msg,[],F[g],c,h),ENC[g]); n+=1; print('   ',tt,r[0]) if (i,h) in((4,1),(9,0)) else 0
            if r[0]!=w: bad+=1; print('DIFF',tt,c,r,w)
        continue
    for nm in names:
        for num in ((1,2,99) if nn else (0,)):
            h=random.randint(0,1); hero(h); it=iter([nm]+random.sample(names,7)); nu=iter([num,random.choice((0,1,2,12345)),random.choice((1,7)),1,2,3,4,5,6]); args=[next(it) if c=='s' else next(nu) for c in A]
            want=NF.render(msg,args,F[g],None,h); want=NF.lines(want,lim,W) if lim else want
            ga=[to_game(a,ENC[g]) if isinstance(a,str) else a for a in args]
            # reference text -> game bytes, but the inserted names use the table's own spelling
            r=pf.run(m,FN[g],b,ga,size=256); w=to_game(want,ENC[g]); n+=1; mx=max(mx,(len(w),tt,w)) 
            if r[0]!=w[:255] or r[1]!=min(len(w),255):
                bad+=1
                if bad<8: print('DIFF',tt,args,r,w)
print('messages',len(MSG),'cases',n,'different',bad,'| longest',mx)
# ordinary messages: old program against new program
n=bad=0; seen=set()
for (g,e),d in T.items():
    try: subs=[d[o:o+s] for o,s in container_parse(d)]
    except Exception: continue
    for x in subs:
        if x[:4]!=b'XL\x13\0': continue
        for row in xl_parse(x,ENC.get(g))['rows']:
            for v in row:
                if isinstance(v,bytes) and v and v[0]!=2 and b'%' in v and v not in seen and b'%' not in re.sub(rb'%[-+#0-9.]*[dsw]|%%',b'',v): seen.add(v)
for g,v in [(g,v) for v in seen for g in FN]:
    a=[random.choice((b'iron sword',b'\x83X\x83\x89')) if c==b's' else random.choice((0,1,-3,42,99999)) for c in re.findall(rb'%[-+#0-9.]*([dsw])',v.replace(b'%%',b''))]
    for size in (256,random.choice((8,40))) if g=='/dqh2/' or b'%w' not in v else (256,):
        n+=1; q,r=pf.run(mo,FN[g],v,a,size=size),pf.run(m,FN[g],v,a,size=size)
        if q!=r and not (len(q[0])>=size-1 and q[0][:-1]==r[0] and q[0][-1]>=0x81): bad+=1; print('ORDINARY DIFF',g,size,v,a,q,r) if bad<8 else 0     # a letter cut in half at the end of a full buffer is left out
for fm in (b'%w',b'%3w',b'%03w',b'%+w',b'%-4w|',b'%f',b'%.1f',b'%5.2f',b'%x',b'%08X',b'%c',b'%u',b'%5s|',b'%-5d|',b'%2d:%02d',b'%%'):
    for v in (0,1,-1,-250,65,123456):
        fl=(v/7,); a=[b'abc'] if b's' in fm else [v,3]
        for g in FN:
            q,r=pf.run(mo,FN[g],fm,a,fl),pf.run(m,FN[g],fm,a,fl); n+=1
            if q!=r: bad+=1; print('ORDINARY DIFF',g,fm,a,q,r)
print('ordinary messages compared',n,'different',bad)
