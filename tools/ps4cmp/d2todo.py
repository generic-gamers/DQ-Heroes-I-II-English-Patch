# To Do line on the adventure log page: real builder with the settings of 0x8dc0b0 (30 px font, 20 px?), width limit 0 (old) and 600 (new, as PS4 0x8dac46)
from d2five import *
def widths(e,t,w):
    Q=0x31320000; e.setup(30.,0,0,0,0,1920.,0.); e.mu.mem_write(STATE+0x27e64,struct.pack('<f',30/36)); e.wf(0x27e5c,20.); e.quads(Q,18)
    e.call(0x8af9dc,[STATE,Q,e.text(t),18,0],f0=w,lr=0x8dc73c); D=[d for d in e.draw(Q,18)]; X=[d[0][2] for d in D]
    return round(max(X)),len(D)//2 if len(D)%2==0 else len(D),len({round(d[0][1]) for d in D})
if __name__=='__main__':
    e=Emu(build17.final()); T=[r for r in A if r[2]==41 and r[5]==0]; old=[widths(e,r[8],0.) for r in T]; new=[widths(e,r[8],600.) for r in T]
    print('To Do texts',len(T),'| wider than 600: before',sum(o[0]>601 for o in old),'after',sum(n[0]>601 for n in new),'| widest before',max(o[0] for o in old),'after',max(n[0] for n in new))
    print('texts up to 600 px changed:',sum(o!=n for o,n in zip(old,new) if o[0]<=600),'| letter count changed',sum(o[1]!=n[1] for o,n in zip(old,new)))
    b=max(range(len(T)),key=lambda i:old[i][0]); print('widest text:',T[b][0],T[b][8],old[b],new[b])
    for r,o,n in zip(T,old,new):
        if r[0]=='TT-22030': print(r[8],o,n)
