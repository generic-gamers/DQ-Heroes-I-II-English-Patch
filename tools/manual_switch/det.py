import numpy as np, glob, pickle, sys, cv2
from PIL import Image
from scipy import ndimage as nd
def comps(m):
    n,lab,st,ce=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8); return n,lab,st
def detect(im):
    a=im[...,:3].astype(int); L=(a[...,0]*3+a[...,1]*6+a[...,2])/10
    out=[]
    for pol in('dark','light'):
        # adaptive: several thresholds so the icon separates from text
        seen=[]
        for thr in((110,90,130) if pol=='dark' else (190,215,170)):
            m=(L<thr) if pol=='dark' else (L>thr)
            n,lab,st=comps(m)
            for i in range(1,n):
                x,y,w,h,ar=st[i]
                if not(11<=h<=36 and 11<=w<=90): continue
                if any(abs(x-s[0])<6 and abs(y-s[1])<6 for s in seen): continue
                c=lab[y:y+h,x:x+w]==i; f=nd.binary_fill_holes(c); fr=f.sum()/(w*h); solid=ar/f.sum(); r=w/h
                hol=1-solid
                if .85<=r<=1.18 and .70<=fr<=.86 and .12<hol<.75: 
                    # circle test
                    yy,xx=np.mgrid[:h,:w]; d=((xx-(w-1)/2)/(w/2))**2+((yy-(h-1)/2)/(h/2))**2
                    iou=(f&(d<=1)).sum()/(f|(d<=1)).sum()
                    if iou<.9: continue
                    k='disc'
                elif 1.5<=r<=3.2 and fr>.93 and .05<hol<.6 and h<=32: k='tab'
                elif 1.5<=r<=2.6 and .70<=fr<=.86 and .08<hol<.6 and h<=34: k='oval'
                else: continue
                seen.append((x,y)); out.append((k,pol,int(x),int(y),int(w),int(h),round(float(fr),2),round(float(hol),2)))
    return out
if __name__=='__main__':
    D={}
    for f in sorted(glob.glob('en/dqh*.png')):
        k=f[3:-4]; im=np.asarray(Image.open(f)); D[k]=detect(im)
    pickle.dump(D,open('det.pkl','wb'))
    import collections; print(collections.Counter((d[0],d[1]) for v in D.values() for d in v))
    # sheet
    items=[(k,d) for k,v in D.items() for d in v if k not in('dqh1_5572','dqh2_8786')]
    for kind in('disc','tab','oval'):
        for pol in('dark','light'):
            I=[(k,d) for k,d in items if d[0]==kind and d[1]==pol]
            if not I: continue
            W=44 if kind=='disc' else 90; c=1760//W; S=Image.new('RGB',(c*W,(len(I)//c+1)*40),(90,90,200))
            for i,(k,d) in enumerate(I):
                t=Image.open(f'en/{k}.png').convert('RGB').crop((d[2]-4,d[3]-4,d[2]+d[4]+4,d[3]+d[5]+4)); S.paste(t,(i%c*W,i//c*40))
            S.save(f'h_{kind}_{pol}.png'); print(kind,pol,len(I),S.size)
