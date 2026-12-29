import pickle,numpy as np,cv2,collections,glob
from PIL import Image,ImageDraw
from scan import gray,SK
D=pickle.load(open('det.pkl','rb')); W=[]
for k,v in D.items():
    if k in SK: continue
    for d in v:
        if d[0] in('tab','oval') and d[4]>=38 and d[5]>=15: W.append((k,d))
# templates: normalise tab to 48x22 and cluster
def nm(k,d): 
    t=gray(k)[d[3]:d[3]+d[5],d[2]:d[2]+d[4]].astype(np.float32); t=cv2.resize(t,(96,40),interpolation=cv2.INTER_AREA); 
    if d[1]=='light': t=255-t
    return (t-t.mean())/(t.std()+1e-6)
cl=[]
for k,d in W:
    n=nm(k,d)
    for c in cl:
        if (n*c[0]).mean()>.8: c[1].append((k,d)); break
    else: cl.append([n,[(k,d)]])
pickle.dump(cl,open('tabs.pkl','wb'))
S=Image.new('RGB',(1000,60*len(cl)),(90,90,200)); dr=ImageDraw.Draw(S)
for i,c in enumerate(cl):
    dr.text((2,i*60+20),f'{i}: {len(c[1])}',fill='white')
    for j,(k,d) in enumerate(c[1][:8]): S.paste(Image.open(f'en/{k}.png').convert('RGB').crop((d[2]-4,d[3]-4,d[2]+d[4]+4,d[3]+d[5]+4)),(60+j*100,i*60+4)); 
    print(i,len(c[1]),collections.Counter((d[1],d[4],d[5]) for k,d in c[1]).most_common(4), c[1][0][0])
S.save('cl.png')
