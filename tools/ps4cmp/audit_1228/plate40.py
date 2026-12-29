import struct,emu,build17
from t10 import E1,ST1
e=E1(build17.final()); mu=e.mu; Q=emu.OBJ
def chk(nm):
    P=0x31098000; mu.mem_write(P,struct.pack('<2f',300.,800.)); got=struct.unpack('<Q',mu.mem_read(0x183f9f8,8))[0]; mu.mem_write(got,struct.pack('<Q',ST1)); e.st1(x=0.,y=0.,size=32.)
    O=0x31020000; mu.mem_write(O,b'\0'*0x800); e.quads(O+0x68,14); mu.mem_write(emu.STR,nm+b'\0'*4)
    e.call(0x20b74c,[O,P,emu.STR],f0=312.); d=[q for q in e.d1(O+0x68,10)]; d=[q for q in d if q[1][:2]!=(0.,0.) and q[0][2]>q[0][0]]
    print(nm,len(d),'x',round(d[0][0][0]-300,1),round(d[-1][0][2]-300,1),'plate 0-312')
for n in(b'WWWWWWWWWW',b'Healix',b'Luceus',b'King Doric'): chk(n)
