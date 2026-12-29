from jpx import *
import struct
d=ent('dqh2',8785); n=struct.unpack_from('<I',d)[0]; print(n,len(d)); S=ld.container(d); print(S and len(S))
for k in range(125,168):
    s=S[k]; 
    if s[:4]!=b'GT1G':
        try: s=ld.kt_decompress(s)
        except Exception as e: print(k,s[:8],e); continue
    im,ti=g1t.decode(s,0); im.save(f'/tmp/m/jp/tu{k}.png')
print(im.size)
