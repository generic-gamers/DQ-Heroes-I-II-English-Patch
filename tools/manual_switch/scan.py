import pickle,numpy as np,cv2,collections,glob
from PIL import Image,ImageDraw
R=[r for r in pickle.load(open('disc.pkl','rb')) if not(r[0]<.6 or (r[1]=='x' and .705<r[0]<.715 and 0))]
print(collections.Counter((r[1],r[3][1],r[3][4],r[3][5]) for r in R).most_common(60))
SK={'dqh1_5572','dqh2_8786','dqh1_5620','dqh2_8869','dqh2_8908','dqh2_8909'}
G={}
def gray(k):
    if k not in G: G[k]=cv2.cvtColor(np.asarray(Image.open(f'en/{k}.png').convert('RGB')),cv2.COLOR_RGB2GRAY)[:1080,:1920]
    return G[k]
# mean template per symbol+size+polarity from real crops with 2 px margin
B=collections.defaultdict(list)
for s,b,k,d in R:
    p,x,y,w,h=d[1:6]; t=gray(k)[y-2:y+h+2,x-2:x+w+2]; B[b,p,w,h].append(t)
T={q:np.mean(v,0).astype(np.uint8) for q,v in B.items() if len(v)>=1}
have=collections.defaultdict(list)
for s,b,k,d in R: have[k].append((d[2]+d[4]/2,d[3]+d[5]/2))
miss=[]
for f in sorted(glob.glob('en/*.png')):
    k=f[3:-4]
    if k in SK: continue
    im=gray(k)
    for (b,p,w,h),t in T.items():
        r=cv2.matchTemplate(im,t,cv2.TM_CCOEFF_NORMED); ys,xs=np.where(r>.8)
        for y,x in sorted(zip(ys,xs),key=lambda q:-r[q]):
            c=(x+2+w/2,y+2+h/2)
            if all(abs(c[0]-q[0])>9 or abs(c[1]-q[1])>9 for q in have[k]): have[k].append(c); miss.append((float(r[y,x]),b,k,('disc',p,int(x+2),int(y+2),w,h)))
print('missed',len(miss))
if miss:
    S=Image.new('RGB',(1760,(len(miss)//40+1)*52),(90,90,200)); dr=ImageDraw.Draw(S)
    for i,(s,b,k,d) in enumerate(miss): S.paste(Image.open(f'en/{k}.png').convert('RGB').crop((d[2]-4,d[3]-4,d[2]+d[4]+4,d[3]+d[5]+4)),(i%40*44,i//40*52)); dr.text((i%40*44,i//40*52+38),f'{s:.2f}{b[0]}',fill='white')
    S.save('miss.png')
pickle.dump((R,miss),open('disc2.pkl','wb'))
for m in miss[:40]: print(m)
