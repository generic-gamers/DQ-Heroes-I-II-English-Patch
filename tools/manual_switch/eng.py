import numpy as np,cv2,csv,re,pickle,collections
from PIL import Image
def load(k): return np.asarray(Image.open(f'/tmp/m/en/{k}.png').convert('RGB')).astype(np.float32).copy()
lum=lambda a:(a[...,0]*3+a[...,1]*6+a[...,2])/10
def bgfill(a,mask,dil=2,r=4):
    m=cv2.dilate(mask.astype(np.uint8),np.ones((2*dil+1,2*dil+1),np.uint8))
    return cv2.inpaint(np.clip(a,0,255).astype(np.uint8),m,r,cv2.INPAINT_TELEA).astype(np.float32)
def layer(a,ink=None,light=False):
    """split a text area into clean background and ink opacity"""
    L=lum(a); med=np.median(L)
    m=(L<med-28) if not light else (L>med+28)
    bg=bgfill(a,m); B=lum(bg)
    if ink is None:
        d=np.percentile(L[m],8) if not light else np.percentile(L[m],92); ink=np.median(a[(L<=d+3) if not light else (L>=d-3)],0)
    I=float(lum(ink)); al=np.clip((B-L)/np.where(abs(B-I)<1,1,B-I),0,1); al[al<.06]=0
    return bg,al,np.asarray(ink,np.float32)
def runs(al,t=.18,gap=1):
    c=(al>t).any(0); out=[]; s=None
    for i,v in enumerate(list(c)+[False]*(gap+1)):
        if v and s is None: s=i; 
        if v: last=i
        if s is not None and not v and i-last>=gap: out.append((s,last+1)); s=None
    return out
def tsv(k):
    R=[]
    for r in csv.DictReader(open(f'/tmp/m/ocr/{k}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE):
        if r['level']=='5' and r['text'].strip(): R.append(dict(line=(int(r['block_num']),int(r['par_num']),int(r['line_num'])),x=int(r['left'])/2,y=int(r['top'])/2,w=int(r['width'])/2,h=int(r['height'])/2,conf=float(r['conf']),t=r['text']))
    return R
DESC=set('gjpqy,;()/[]Q|')
def harvest(k):
    a=load(k); G=[]
    lines=collections.defaultdict(list)
    for w in tsv(k): lines[w['line']].append(w)
    for ln,W in lines.items():
        bots=[]
        items=[]
        for w in W:
            if w['conf']<80 or not re.fullmatch(r"[A-Za-z0-9'’.,:;!?()/*\-—]+",w['t']): continue
            x0,y0,x1,y1=int(w['x'])-3,int(w['y'])-6,int(w['x']+w['w'])+4,int(w['y']+w['h'])+7
            if x0<4 or y0<4: continue
            s=a[y0:y1,x0:x1]
            if s.size==0 or lum(s).std()<8: continue
            light=np.median(lum(s))<110
            try: bg,al,ink=layer(s,light=light)
            except Exception: continue
            r=runs(al); 
            if len(r)!=len(w['t']): continue
            gl=[]
            for (p,q),c in zip(r,w['t']):
                rows=np.where((al[:,p:q]>.18).any(1))[0]; gl.append((c,x0+p,x0+q,y0+rows[0],y0+rows[-1]+1))
            b=[g[4] for g in gl if g[0] not in DESC and g[0].isalnum()]; bots+=b
            items.append((w['t'],gl,x0,y0,al,ink,light))
        if not bots: continue
        base=int(collections.Counter(bots).most_common(1)[0][0])
        asc=[base-g[3] for it in items for g in it[1] if g[0] in 'hklbd']; ow=[g[2]-g[1] for it in items for g in it[1] if g[0] in 'oe']
        for t,gl,x0,y0,al,ink,light in items:
            for i,(c,p,q,u,v) in enumerate(gl):
                G.append(dict(k=k,line=ln,c=c,al=al[u-y0:v-y0,p-x0:q-x0],dy=u-base,asc=np.median(asc) if asc else 0,ow=np.median(ow) if ow else 0,ink=ink,light=light,next=(gl[i+1][0],gl[i+1][1]-q) if i+1<len(gl) else None,prev=(gl[i-1][0],p-gl[i-1][2]) if i else None,y=base,x=p))
    return G
if __name__=='__main__':
    import glob,os
    A=[]
    for f in sorted(glob.glob('/tmp/m/ocr/*.tsv')): A+=harvest(os.path.basename(f)[:-4])
    pickle.dump(A,open('/tmp/m/glyphs.pkl','wb')); print(len(A))
    for k,yr in (('dqh1_5626',(200,440)),('dqh1_5659',(380,520)),('dqh2_8877',(190,480)),('dqh2_8900',(360,520)),('dqh2_8890',(240,360)),('dqh2_8890',(690,730)),('dqh2_8904',(300,480))):
        L=collections.defaultdict(list)
        for g in A:
            if g['k']==k and yr[0]<g['y']<yr[1]: L[g['line']].append(g)
        print(k,[(g[0]['y'],float(g[0]['asc']),float(g[0]['ow']),len(g),min(q['x'] for q in g),''.join(q['c'] for q in g)[:14]) for g in L.values()], g[0]['ink'] if 0 else '')
    # alphabet sizes
    print(collections.Counter((g['k'][:4],float(g['asc']),float(g['ow'])) for g in A if not g['light']).most_common(40))
