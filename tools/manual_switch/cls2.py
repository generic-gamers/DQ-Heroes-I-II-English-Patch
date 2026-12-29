import pickle,numpy as np,cv2,collections
from PIL import Image,ImageDraw
D=pickle.load(open('det.pkl','rb'))
yy,xx=np.mgrid[:32,:32]; RR=np.hypot(xx-15.5,yy-15.5)/16
SKIP={'dqh1_5572','dqh2_8786','dqh1_5620','dqh2_8869','dqh2_8908','dqh2_8909'}
C=[]
for k,v in D.items():
    if k in SKIP: continue
    im=cv2.cvtColor(np.asarray(Image.open(f'en/{k}.png').convert('RGB')),cv2.COLOR_RGB2GRAY).astype(float)
    for d in v:
        if d[0]!='disc' or d[4]<14 or d[4]>32: continue
        p,x,y,w,h=d[1:6]; t=im[y:y+h,x:x+w]; bg=np.concatenate([im[y-2,x:x+w],im[y+h+1,x:x+w]]); bg=np.median(bg)
        t=cv2.resize(t,(32,32),interpolation=cv2.INTER_AREA); ring=np.median(t[(RR>.78)&(RR<.92)]); 
        if abs(bg-ring)<60: continue
        n=np.clip((t-ring)/(bg-ring),0,1.2)            # 0 = icon colour, 1 = background/symbol
        ann=n[(RR>.72)&(RR<.88)]; cen=n[RR<.16].mean(); mid=n[(RR>.2)&(RR<.65)].mean()
        C.append((k,d,n,float(np.percentile(ann,85)),float(cen),float(mid)))
# discs: thick ring means the band .60-.88 is icon-coloured somewhere, letters 'o' have an empty middle
def isdisc(c): return (c[4]<.45 and c[3]<.5) or (c[4]>.6 and c[2][(RR>.35)&(RR<.6)].min()<.15 and c[3]<.5 and c[5]<.62)
I=[c for c in C if isdisc(c)]; print(len(C),len(I))
