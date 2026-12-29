from emu import *
import pickle,re,sys
base=pickle.load(open('/tmp/w/base11a.pkl','rb')); new=build17.final()
A=0x31310000
def und(L): return L[::2] if L[::2]==L[1::2] else L
def names(recs,tag):
    e=Emu(recs)
    for i,(nm,off,cnt) in enumerate((('Lazarel',0x27ee4,0x27fa4),('Teresa',0x27f44,0x27fa8))):
        cap=struct.unpack('<I',e.mu.mem_read(0x9076e8,4))[0]>>5&0xffff
        n=e.call(0x907740,[STATE,STATE+off,cap,e.text(nm)]); e.mu.mem_write(STATE+cnt,struct.pack('<I',n))
    for t in ("I'm scared, \\eS2!","Me and \\eS3 will help","\\eS0 and \\eS1 go"):
        e.setup(cap1=1); e.quads(A,100); n=e.call(0x8af9dc,[STATE,A,e.text(t),100,0]); d=e.draw(A,100)
        ws=[round(r[2]-r[0],1) for r,u,c in d][::2]
        print(tag,repr(t),'->',und(letters(e,d)),'letter widths',sorted(set(ws)))
        o=0x31090000; sc=0x31091000; e.mu.mem_write(sc,struct.pack('<ff',36,36)); e.call(0x8b5e4c,[STATE,STR,sc,o,1]); 
        end=max(r[2] for r,u,c in d)-100; print('     measured',round(e.rf(o),1),'drawn end',round(end,1))
def dialogue(recs,text,boxw,pad,L,reveal=None,size=36.0,spc=8.0):
    e=Emu(recs); mu=e.mu
    P=0x31240000; mu.mem_write(P,struct.pack('<QQQIIB',0,1,0x31320000,1000,0,1)); 
    c=struct.unpack('<Q',mu.mem_read(0x183bf18,8))[0]; mu.mem_write(c,struct.pack('<Q',P)); e.quads(0x31320000,600)
    RN=0x31210000; c=struct.unpack('<Q',mu.mem_read(0x183d708,8))[0]; mu.mem_write(c,struct.pack('<Q',RN)); mu.mem_write(RN+0xc0a8,struct.pack('<Q',RN+0xa8)); mu.mem_write(RN+0xc0d0,struct.pack('<i',-1))
    a1,a2,a3,a4,sty=[0x31220000+0x100*i for i in range(5)]
    mu.mem_write(a1,struct.pack('<ff',100,100)); mu.mem_write(a2,struct.pack('<ff',boxw,240)); mu.mem_write(a3,struct.pack('<ff',size,size)); mu.mem_write(a4,struct.pack('<ff',pad,20))
    st=bytearray(0x60); struct.pack_into('<Q',st,0,e.text(text)); struct.pack_into('<f',st,0xc,spc); struct.pack_into('<i',st,0x10,L); st[0x15]=1; struct.pack_into('<I',st,0x1c,0x4b0); struct.pack_into('<i',st,0x20,-1); struct.pack_into('<ii',st,0x28,-1,-1); mu.mem_write(sty,bytes(st))
    e.setup(); e.call(0x9a8700,[OBJ,a1,a2,a3,a4,sty])
    tot,lines=struct.unpack('<ii',mu.mem_read(OBJ+0x74,8)); n=tot if reveal is None else min(reveal,tot); mu.mem_write(OBJ+0x4e0,struct.pack('<I',n))
    hw=0x3f800000; 
    e.call(0x9aa23c,[OBJ,0,OBJ+0x8a,n,OBJ+0x48,OBJ+0x7c,0,0],f0=spc)
    b,en=struct.unpack('<QQ',mu.mem_read(RN+0xa8,16)); d=e.draw(b,(en-b)//0x48)
    rows={}
    for (r,u,cc),ch in list(zip(d,letters(e,d)))[::2]: rows.setdefault(round(r[1]),[]).append((r[0],ch,r[2]))
    print('  glyphs',tot,'lines',lines,'scale x',round(e.rf(OBJ+0x7c),1),'right edge',round(max(x[2] for v in rows.values() for x in v)) ,'limit',100+boxw-pad)
    for y in sorted(rows): print('     |'+''.join(c for x,c,_ in rows[y]))
    return e
if __name__=='__main__':
    names(base,'v1.22'); names(new,'new  ')
    auto="This game features an autosave function. Do not turn\noff the power while your data is being saved.\nAutosave uses a single save slot.  "
    for r,t in ((base,'v1.22'),(new,'new')): print(t,'autosave'); dialogue(r,auto,1100,60,3)
    print('new, reveal 25'); dialogue(new,auto,1100,60,3,reveal=25)
    b="Eeeeeep! What's the Dunisian army doing here with a\nsplattalion of elite monsters!? We have to hold them\nback until the others arrive!  "
    for r,t in ((base,'v1.22'),(new,'new')): print(t,'battle box, 2 lines'); dialogue(r,b,900,40,2,size=30.0)
    print('new, unbroken PS4 string'); dialogue(new,b.replace('\n',' ').strip(),900,40,3)
