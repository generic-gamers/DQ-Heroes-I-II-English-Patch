# picture of both name entry windows from the emulated draw data and the new font textures
import io,contextlib,sys,pickle
src=open('kbwin.py').read().replace("dq1(); dq2(); print('wrong',len(err))","")
src=src.replace("def letters(L,lo,hi):\n        D=[]","def letters(L,lo,hi):\n        D=[]; PIC1.append([r for a,b in L if lo<=a-O<hi for r in e.d1(a,(b-a)//0x48)])").replace("def letters(L,lo,hi):\n            D=[]","def letters(L,lo,hi):\n            D=[]; PIC2.append([r for a,b in L if lo<=a<hi for r in e.draw(a,(b-a)//0x48)])")
PIC1=[]; PIC2=[]; exec(src); 
with contextlib.redirect_stdout(io.StringIO()): dq1(); dq2()
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); import g1t
from PIL import Image,ImageDraw
F=pickle.load(open('/tmp/w/trial36/build/font_entries.pkl','rb')); out=Image.new('RGB',(1240,1060),(20,24,60)); d=ImageDraw.Draw(out)
def draw(L,atlas,oy):
    for r in L:
        (x,y,x2,y2),(u,v,u2,v2)=r[0],r[1]
        if (u,v)==(0.,0.) or x2<=x: continue
        c=atlas.crop((round(u*atlas.width),round(v*atlas.height),round(u2*atlas.width),round(v2*atlas.height))).resize((max(1,round(x2-x)),max(1,round(y2-y))),Image.LANCZOS); out.paste((255,255,255),(round(x)-340,round(y)-540+oy),c.split()[3])
for k,(P,a,bx,wn,nm) in enumerate(((PIC1,F[('/dqh1/',13)],(766,552,1150,632),(356,636,1564,1028),5),(PIC2,F[('/dqh2/',55)],(782,552,1134,632),(488,636,1432,1028),4))):
    at,_=g1t.decode(bytes(a),0); at=at.convert('RGBA'); oy=k*530
    for q in(bx,wn): d.rectangle((q[0]-340,q[1]-540+oy,q[2]-340,q[3]-540+oy),fill=(10,12,40),outline=(120,150,220))
    draw(P[0],at,oy); draw(P[1],at,oy)
    draw([p for p in P[2:] if 8<=len([r for r in p if r[1][:2]!=(0.,0.)])][-2 if k==0 else 3],at,oy)
out.save('/tmp/w/kb.png')
