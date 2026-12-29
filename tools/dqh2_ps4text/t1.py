from emu import *
import pickle
base=pickle.load(open('/tmp/w/base11a.pkl','rb'))
def go(recs,name):
    print('=====',name); e=Emu(recs); A=0x31310000
    def one(t,cap,ra=RET,fn=0x8af9dc,**k):
        e.setup(**k); e.quads(A,cap); n=e.call(fn,[STATE,A,e.text(t),cap,0],lr=ra); d=e.draw(A,cap); L=letters(e,d)
        ys=sorted(set(round(r[1]) for r,u,c in d)); w=max(r[2] for r,u,c in d)-min(r[0] for r,u,c in d); return n&0xffffffff,L,len(ys),round(w)
    print('boss 10  ',one('knight aberrant',10)); print('imm fn   ',one('knight aberrant',12,fn=0x8c1080))
    print('bag 8    ',one('Ingredients',8),one('Important Items',8),one('(By Type)',8)); print('icon     ',one('\\eP2 By Name',8)); 
    print('subtitle ',one('we bring the warriors who repelled the Dunisians, as per your command.',64,cap1=0))
    print('menu name',one('mini medal',12)); print('short    ',one('OK',8))
    return e,one
e,one=go(base,'v1.22'); e,one=go(build17.final(),'new'); print('heap bytes',e.allocsz,'allocations',e.allocs)
