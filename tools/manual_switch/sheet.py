import glob,re,os
from PIL import Image,ImageDraw
en={}
for p in glob.glob('/mnt/attach/outputs/Final_English_Graphics/*/NSW_dqh*_tex0.png'):
    m=re.search(r'NSW_(dqh\d)_e(\d+)_tex0',p)
    if not m: continue
    k=(m[1],int(m[2]))
    if os.path.exists(f'/tmp/m/jp/{k[0]}_{k[1]}.png'): en[k]=p; Image.open(p).convert('RGBA').save(f'/tmp/m/en/{k[0]}_{k[1]}.png')
print(len(en),set(Image.open(f).size for f in glob.glob('/tmp/m/en/*')))
import numpy as np
a=np.asarray(Image.open('/tmp/m/en/dqh1_5621.png'));print(a[1100:,:,:3].max(),a[:,1930:,:3].max(),a[1070,1000],a[1090,1000],a[500,1915],a[500,1925])
for g in('dqh1','dqh2'):
    K=sorted(k for k in en if k[0]==g and k[1] not in(5572,8786))
    for part in range(0,len(K),12):
        S=Image.new('RGB',(4*480,6*272))
        for i,k in enumerate(K[part:part+12]):
            for j,d in enumerate(('en','jp')):
                t=Image.open(f'/tmp/m/{d}/{k[0]}_{k[1]}.png').convert('RGB').crop((0,0,1920,1080)).resize((478,269))
                ImageDraw.Draw(t).text((4,4),f'{k[1]} {d}',fill=(255,0,0)); S.paste(t,(i%4*480,(i//4*2+j)*272))
        S.save(f'/tmp/m/s_{g}_{part//12}.png')
