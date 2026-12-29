import sys
from PIL import Image,ImageDraw
# zoom.py out scale dir/k:x0,y0,x1,y1 ...  with a ruler every 10 px
o,s=sys.argv[1],int(sys.argv[2]); I=[]
for a in sys.argv[3:]:
    p,b=a.split(':'); b=tuple(map(int,b.split(','))); t=Image.open(p+'.png').convert('RGB').crop(b); t=t.resize((t.width*s,t.height*s),Image.LANCZOS); c=Image.new('RGB',(t.width+34,t.height+14),'white'); c.paste(t,(34,14)); d=ImageDraw.Draw(c)
    for x in range(-(-b[0]//10)*10,b[2],10):
        X=34+(x-b[0])*s; d.line((X,8,X,14),fill='black'); 
        if x%50==0: d.text((X-8,-2),str(x),fill='red')
    for y in range(-(-b[1]//10)*10,b[3],10):
        Y=14+(y-b[1])*s; d.line((28,Y,34,Y),fill='black'); 
        if y%20==0: d.text((2,Y-5),str(y),fill='red')
    I.append((p,c))
W=1600; x=y=h=0; pos=[]
for p,c in I:
    if x+c.width>W and x: x=0; y+=h+4; h=0
    pos.append((x,y)); x+=c.width+6; h=max(h,c.height)
S=Image.new('RGB',(W,y+h),'blue')
for (p,c),q in zip(I,pos): S.paste(c,q)
S.save(o); print(S.size)
