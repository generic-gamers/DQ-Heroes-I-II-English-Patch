import struct,bisect
d=open('/tmp/w/pt/main_upd.bin','rb').read()
u=lambda o:struct.unpack_from('<I',d,o)[0]; q=lambda o:struct.unpack_from('<Q',d,o)[0]
m=u(4); assert d[m:m+4]==b'MOD0'
dy=m+struct.unpack_from('<i',d,m+4)[0]; D={}
rel=[]
while q(dy): D[q(dy)]=q(dy+8); dy+=16
st,sy=D[5],D[6]; n=u(D[4]+4) if 4 in D else (st-sy)//24
S=[]
for i in range(n):
    nm,inf,oth,sh,v,sz=struct.unpack_from('<IBBHQQ',d,sy+24*i)
    e=d.index(b'\0',st+nm); S.append((d[st+nm:e].decode(),v,sz,sh))
plt={}
if 23 in D:
    for o in range(D[23],D[23]+D[2],24):
        r,i,a=struct.unpack_from('<QQq',d,o); plt[r]=S[i>>32][0]
