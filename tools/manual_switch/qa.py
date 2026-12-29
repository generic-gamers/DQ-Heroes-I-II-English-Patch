import glob,os,sys
from PIL import Image,ImageDraw
ks=sorted(os.path.basename(f)[:-4] for f in glob.glob('en/*.png') if '5572' not in f and '8786' not in f); n=6
for i in range(0,len(ks),n):
    S=Image.new('RGB',(1840,3*520))
    for j,k in enumerate(ks[i:i+n]):
        p=f'out/{k}.png'; t=Image.open(p if os.path.exists(p) else f'en/{k}.png').convert('RGB').crop((0,0,1920,1080)).resize((918,516),Image.LANCZOS); ImageDraw.Draw(t).text((5,5),k+('' if os.path.exists(p) else ' unchanged'),fill='red'); S.paste(t,(j%2*920,j//2*520))
    S.save(f'qa_{i//n:02d}.png')
print(len(ks),(len(ks)-1)//n+1)
