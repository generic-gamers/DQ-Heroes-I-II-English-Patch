import sys; src=open('d1win.py').read().split("J=[")[0]; exec(src)
P=[(0x1a2830,0x1a2c5c,28,['TT-02846','TT-02865']),(0x296d28,0x296de8,32,[r[0] for r in rng(2580,2629)]),(0x1f7770,0x1f77e4,32,[r[0] for r in rng(2580,2600)]),(0x283210,0x283514,32,[r[0] for r in rng(2580,2600)])]
D={r[0]:r for r in A}; OUT=0x31094000
for m,b_,sz,T in P:
    bad=0
    for t in T:
        b=to_game(D[t][8],'cp932'); mu.mem_write(emu.STR,b+b'\0'*4); mu.mem_write(OUT,struct.pack('<4f',sz,sz,0,0))
        e.st1(x=100.,y=100.,size=float(sz)); mu.reg_write(emu.X[5],1); mu.reg_write(emu.X[6],0)
        n=e.call(0x15dcb8,[ST1,emu.STR,OUT,OUT+8,0],f0=8.0,f1=1920.0,lr=m+4); w,h=struct.unpack('<2f',mu.mem_read(OUT+8,8)); n&=0xffffffff
        e.st1(x=100.,y=100.,size=float(sz)); mu.mem_write(ST1+0x24,struct.pack('<f',8.)); e.quads(Q,460); mu.reg_write(emu.X[5],0); k=e.call(0x158db4,[ST1,Q,emu.STR,460,0],lr=b_+4)&0xffffffff
        d=[q for q in e.d1(Q,460) if q[1][:2]!=(0.,0.)]; H=max(q[0][3] for q in d)-100
        if k>n+4 or abs(h-H)>9: bad+=1; print(t,'measured',n,w,h,'built',k,H) if bad<4 else 0
    print(hex(m),'texts',len(T),'disagree',bad)
