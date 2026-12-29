# clean parchment of each page design: middle value over all pages of the design, ink and pictures of single pages drop out
import numpy as np,warnings; from PIL import Image
G={'d1g':('dqh1',list(range(5621,5632))+list(range(5643,5663))),'d1c':('dqh1',range(5632,5643)),'d2w':('dqh2',range(8838,8869)),'d2g':('dqh2',range(8872,8908))}
warnings.simplefilter('ignore')
for n,(g,E) in G.items():
    S=np.stack([np.asarray(Image.open(f'/tmp/m/{d}/{g}_{e}.png').convert('RGB'))[:1080,:1920] for e in E for d in('en','jp')])
    L=(S[...,0]*3.+S[...,1]*6+S[...,2])/10; med=np.median(L,0)
    # second pass: middle of the values that lie near the bright half
    out=np.zeros((1080,1920,3),np.float32); hi=np.percentile(L,62,axis=0)
    for y in range(0,1080,60):
        s=S[:,y:y+60].astype(np.float32); m=np.abs(L[:,y:y+60]-hi[y:y+60])<14; s[~m]=np.nan; out[y:y+60]=np.nanmedian(s,0)
    np.save(f'/tmp/m/plate_{n}.npy',out); Image.fromarray(np.clip(np.nan_to_num(out),0,255).astype(np.uint8)).save(f'/tmp/m/plate_{n}.png'); print(n,S.shape,np.isnan(out).sum())
