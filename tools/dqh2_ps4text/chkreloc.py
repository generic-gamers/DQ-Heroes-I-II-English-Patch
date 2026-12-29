import build17 as B,capstone,struct,pickle
cs=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
fin=B.final(); new,mp=B.REL
back={}
for a,n,d in mp: print(hex(a),n,'->',hex(d),hex(d+n))
for a,n,d in mp:
    for k in range(n): back[d+k]=a+k
bad=0;cnt=0
for (a,b),(na,nb) in zip(B.base,new):
    if a%4 or a>=0xdc3000: assert (a,b)==(na,nb); continue
    for k in range(0,len(b)&~3,4):
        if 0xdc2ca8<=a+k<0xdc2d0c: assert b[k:k+4]==nb[k:k+4]; continue
        x=list(cs.disasm(b[k:k+4],a+k)); y=list(cs.disasm(nb[k:k+4],na+k)); cnt+=1
        if not x: assert b[k:k+4]==nb[k:k+4]; continue
        x,y=x[0],y[0]; ox,oy=x.op_str,y.op_str
        if x.mnemonic[:2] in('b','bl') or x.mnemonic.startswith('b.') or x.mnemonic in('cbz','cbnz','tbz','tbnz','adr'):
            if '#' in oy: h,t=oy.rsplit('#',1); t=int(t,0); oy=h+'#'+hex(back.get(t,t))
        if (x.mnemonic,ox)!=(y.mnemonic,oy): bad+=1; print(hex(a+k),x.mnemonic,ox,'|',y.mnemonic,y.op_str)
print('instructions',cnt,'differences',bad)
