"""PlayStation prompts inside the screenshots -> Switch buttons. Large prompts: cut from the Japanese Switch pages; small HUD prompts: the manual's own button art, scaled."""
from build import *
JP={}
def jp(n):
    if n not in JP: JP[n]=np.asarray(Image.open(f'/tmp/m/jp/{n}.png').convert('RGB')).astype(np.float32)
    return JP[n]
def ell(a,dst,src,sc,srx,sry,soft=1.):   # ellipse of a Japanese picture placed at dst (cx,cy,rx,ry)
    cx,cy,rx,ry=dst; x0,x1,y0,y1=int(cx-rx-2),int(cx+rx+3),int(cy-ry-2),int(cy+ry+3); yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    u=(xx-cx)/rx; v=(yy-cy)/ry; m=cv2.remap(jp(src),sc[0]+u*srx,sc[1]+v*sry,cv2.INTER_CUBIC); d=(1-np.hypot(u,v))*min(rx,ry); A=np.clip(d/soft+.5,0,1)[...,None]; a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-A)+np.clip(m,0,255)*A
def small(a,items,h):
    for x,y,n in items:
        S=icon(n,h,x,y); yy,xx=np.mgrid[int(y-h/2-1):int(y+h/2+2),int(x-h/2-1):int(x+h/2+2)]; r=a[yy[0,0]:yy[-1,0]+1,xx[0,0]:xx[0,-1]+1]; paste(a,S)
def strip(a,box):    # label removed: every column gets the colours left and right of the box
    x0,y0,x1,y1=box; l=a[y0:y1,x0-3:x0].mean(1); r=a[y0:y1,x1:x1+3].mean(1); t=np.linspace(0,1,x1-x0)[None,:,None]; a[y0:y1,x0:x1]=l[:,None]*(1-t)+r[:,None]*t
def tabjp(a,x,y,src,box,sc=1.):
    X0,Y0,X1,Y1=box; t=jp(src)[Y0:Y1,X0:X1]; w,h=round((X1-X0)*sc),round((Y1-Y0)*sc); t=cv2.resize(t,(w,h),interpolation=cv2.INTER_CUBIC); a[y:y+h,x:x+w]=np.clip(t,0,255)
SHOTFIX={
 'dqh1_5622':lambda a:(ell(a,(439,751,8.6,8.6),'dqh1_5622',(441,793),8.6,8.6),ell(a,(415,777,8.6,8.6),'dqh1_5622',(419.5,814.5),8.6,8.6),ell(a,(463,776.5,15,15),'dqh1_5622',(462.3,813.8),14,14)),
 'dqh1_5631':lambda a:(ell(a,(1443,480,15.5,15.5),'dqh1_5631',(1476.5,455.5),16,16),small(a,[(758,981.5,'B')],12)),
 'dqh1_5658':lambda a:(ell(a,(356,785.5,16.5,11.5),'dqh1_5661',(1418.5,828.5),17,11.5),small(a,[(1335,652,'A'),(1367,652,'B')],9)),
 'dqh1_5661':lambda a:(ell(a,(1473,817,19,14),'dqh1_5661',(1418.5,828.5),17,11.5),),
 'dqh1_5647':lambda a:(small(a,[(683,704.5,'Y')],12),),
 'dqh1_5652':lambda a:([ell(a,(673.4,y,7.8,7.8),'dqh1_5652',(673,Y),7.8,7.8) for y,Y in((423.5,422.5),(462,462),(501.5,501.5))],strip(a,(1096,380,1150,393)),tabjp(a,1122,381,'dqh2_8883',(1132,437,1145,448)),tabjp(a,1137,381,'dqh2_8883',(1147,437,1160,448))),
 'dqh1_5653':lambda a:(small(a,[(1532,647,'Y'),(1629,647,'X'),(1728,647,'B')],14),),
 'dqh1_5654':lambda a:(small(a,[(1028.5,813.5,'Y'),(1099.5,813.5,'X'),(1173,813.5,'B')],13),),
 'dqh1_5646':lambda a:(small(a,[(485.5,769.5,'X')],10),strip(a,(616,763,659,775)),small(a,[(651,769.5,'MINUS')],10)),
 'dqh2_8873':lambda a:(ell(a,(1562,830,6.3,6.3),'dqh2_8873',(1565,829),6.3,6.3),ell(a,(1597,830,6.3,6.3),'dqh2_8873',(1600.7,829),6.3,6.3),ell(a,(1579.5,848,6.6,6.6),'dqh2_8873',(1583,846),6.6,6.6),ell(a,(1579.5,812,12,12),'dqh2_8873',(1583,811),12,12),strip(a,(1471,879,1499,892)),tabjp(a,1479,878,'dqh2_8873',(1475,877,1488,891))),
 'dqh2_8883':lambda a:(strip(a,(1131,435,1190,449)),tabjp(a,1160,437,'dqh2_8883',(1132,437,1145,448)),tabjp(a,1175,437,'dqh2_8883',(1147,437,1160,448)),small(a,[(1137.5,475,'Y')],11)),
 'dqh2_8888':lambda a:(a.__setitem__((slice(355,368),slice(1342,1387)),a[355:368,1339:1342].mean(1)[:,None]),small(a,[(1379,361.5,'MINUS')],10)),
 'dqh2_8894':lambda a:(small(a,[(623,628,'Y'),(691,628,'X'),(761,628,'B'),(811,628,'A')],13),),
 'dqh2_8880':lambda a:(small(a,[(1354.5,750,'Y'),(1406,750,'X'),(1459,750,'B'),(1497.5,750,'A')],10),),
 'dqh2_8900':lambda a:(small(a,[(1350.5,815,'Y'),(1391,815,'X'),(1432.5,815,'B'),(1462.5,815,'A')],8),),
 'dqh2_8881':lambda a:(small(a,[(772,665,'Y'),(811,665,'X'),(851,665,'B')],8),strip(a,(875,660,893,670)),small(a,[(886,665,'ZR')],9),small(a,[(1331,665,'Y'),(1370.5,665,'X'),(1411,665,'B'),(1439.5,665,'A')],8)),
 'dqh2_8902':lambda a:(ell(a,(1636,772.5,10,7.2),'dqh1_5661',(1418.5,828.5),17,11.5),),
}
AT=np.asarray(Image.open('/tmp/m/jp/at_8769_0.png').convert('RGBA'))
def atl(n,h):    # button of the DQH2 battle HUD (own texture of the Switch game)
    x,y={'Y':(570,120),'X':(630,120),'A':(690,124),'B':(750,124)}[n]; t=AT[y-32:y+33,x-32:x+33]; nn,lab=cv2.connectedComponents((t[...,3]>60).astype(np.uint8)); m=lab==lab[32,32]; ys,xs=np.where(m); t=t[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32); t[...,:3]*=t[...,3:]/255
    q=cv2.resize(t,(round(t.shape[1]*h/t.shape[0]),h),interpolation=cv2.INTER_AREA); al=np.clip(q[...,3]/255,0,1); return Sp(np.clip(q[...,:3]/np.maximum(al,1e-3)[...,None]*1,0,255),al,0,0)
def tu134(a):
    o=a.copy()
    for x,n in((88.5,'Y'),(219,'X'),(353,'B')): S=atl(n,25); paste(a,S,x-S.w/2,523-S.h/2)
    a[534:]=o[534:]
def tu147(a):
    o=a.copy()
    for x,X in((83.5,84.5),(214,219.5),(348,357.3)): ell(a,(x,492,12.3,12.3),'tu147',(X,490),12.3,12.3)
    a[484:487,20:262]=o[484:487,20:262]
SHOTFIX.update(tu134=tu134,tu147=tu147)
if __name__=='__main__':
    import os
    for k,f in SHOTFIX.items():
        p=f'/tmp/m/out/{k}.png'; p=p if os.path.exists(p) else f'/tmp/m/en/{k}.png'
        o=np.asarray(Image.open(p).convert('RGBA')).copy(); a=o[...,:3].astype(np.float32); f(a); o[...,:3]=np.clip(np.rint(a),0,255); Image.fromarray(o).save(f'/tmp/m/out/{k}.png')
