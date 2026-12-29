import pickle,sys,collections,re
from eng import *
sys.path.insert(0,'/mnt/attach/outputs/project_backup_2026-11-16/claude/DQHeroes/tools')
from manswap import cut_icon
J=np.asarray(Image.open('/tmp/m/jp/dqh2_8869.png').convert('RGBA'))
SPR={k:cut_icon(J,b) for k,b in {'ZL':(172,248,30,30),'L':(172,310,30,27),'ZR':(172,688,30,30),'MINUS':(172,608,30,30),'PLUS':(172,648,30,30),'R':(992,254,30,27),'Y':(992,284,30,30),'X':(1051,284,29,30),'A':(1109,284,30,30),'B':(1168,284,30,30)}.items()}
MAP={'sq':'Y','tri':'X','cir':'A','x':'B','L1':'L','R1':'R','L2':'ZL','R2':'ZR'}
R,_=pickle.load(open('/tmp/m/disc2.pkl','rb')); cl=pickle.load(open('/tmp/m/tabs.pkl','rb')); N=['R1','R2','L1','R3','L2']
GL=pickle.load(open('/tmp/m/glyphs.pkl','rb'))
class Sp:   # sprite: rgb + opacity, y = top relative to page (line based), w,h
    def __init__(s,rgb,al,x,y): s.rgb,s.al,s.x,s.y=rgb,al,x,y; s.w,s.h=al.shape[1],al.shape[0]; s.tag=''
def icon(name,h,cx=None,cy=None,x=None):
    S=SPR[name]; k=h/30; w=max(1,round(S.shape[1]*k)); hh=max(1,round(S.shape[0]*k))
    p=S.astype(np.float32); p[...,:3]*=p[...,3:]/255; q=cv2.resize(p,(w,hh),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); al=np.clip(q[...,3]/255,0,1)
    rgb=np.clip(q[...,:3]/np.maximum(al,1e-3)[...,None],0,255)
    return Sp(rgb,al,int(round(cx-w/2)) if cx is not None else (x or 0),int(round(cy-hh/2)))
def paste(a,s,x=None,y=None):
    x=int(round(s.x if x is None else x)); y=int(round(s.y if y is None else y)); r=a[y:y+s.h,x:x+s.w]; A=s.al[...,None]; r[:]=r*(1-A)+s.rgb*A
def clean(a,box,light=False,k=41,thr=24):
    """box -> (background without ink, opacity) ; ink found against the local background, artwork is left alone"""
    x0,y0,x1,y1=box; p=30; X0,Y0,X1,Y1=max(0,x0-p),max(0,y0-p),min(1920,x1+p),min(1080,y1+p); s=a[Y0:Y1,X0:X1]; L=lum(s)
    ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); u=(255-L if light else L).astype(np.uint8); cloc=cv2.morphologyEx(u,cv2.MORPH_CLOSE,ker).astype(np.float32); cloc=255-cloc if light else cloc; cloc=cv2.blur(cloc,(9,9))
    m=((cloc-L) if not light else (L-cloc))>thr; box_m=np.zeros_like(m); box_m[y0-Y0:y1-Y0,x0-X0:x1-X0]=1; m0=m&box_m
    nn,lab=cv2.connectedComponents(m0.astype(np.uint8),connectivity=8); core=(L<np.minimum(105,cloc-60)) if not light else (L>165); keep=np.zeros(nn,bool); keep[np.unique(lab[core&m0])]=1; keep[0]=0; m0=keep[lab]; m=m0|(m&~box_m&core)
    bg=bgfill(s,m0|(m&~box_m),2); return bg[y0-Y0:y1-Y0,x0-X0:x1-X0],s[y0-Y0:y1-Y0,x0-X0:x1-X0].copy(),m0[y0-Y0:y1-Y0,x0-X0:x1-X0]
def split(a,box,light=False,gap=8,icons=()):
    """words of one text line as sprites; returns (background, words)"""
    x0,y0,x1,y1=box; bg,s,m=clean(a,box,light); L,B=lum(s),lum(bg)
    md=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
    ink=8. if not light else 250.; al=np.clip((B-L)/(B-ink),0,1)*md
    for (ix,iy,iw,ih) in icons: al[max(0,iy-y0):iy-y0+ih,max(0,ix-x0):ix-x0+iw]=1
    al[al<.05]=0; A=np.maximum(al,1e-3)[...,None]; rgb=np.clip((s-(1-A)*bg)/A,0,255); W=[]
    for p,q in runs(al,.15,gap): W.append(Sp(rgb[:,p:q],al[:,p:q],x0+p,y0))
    return bg,W
def discs(k): return [(b,d) for s,b,kk,d in R if kk==k]
def tabs(k): return [(N[i],d) for i in range(5) for kk,d in cl[i][1] if kk==k]
SHOT=lambda k,d: False
# ---------- new words in the lettering of the pages
_w=collections.defaultdict(list)          # stroke thickness of a line of text, measured on its l and I
for g in GL:
    if g['c'] in 'lI' and g['al'].shape[0]>11: _w[g['k'],g['line']].append(float(g['al'].sum()/g['al'].shape[0]))
WL={q:float(np.median(l)) for q,l in _w.items()}
def weight(k,y0,y1): return float(np.median([WL[g['k'],g['line']] for g in GL if g['k']==k and y0<g['y']<y1 and (g['k'],g['line']) in WL]))
class Font:
    def __init__(s,game,asc,ow,keys=None,lines=None,light=False,wt=None,fb=None):
        s.wt=wt; s.asc=asc; s.ow=ow
        s.G=collections.defaultdict(list); s.pair=collections.defaultdict(list); s.ra=collections.defaultdict(list)
        for g in GL:
            if g['k'][:4]!=game or g['light']!=light or abs(g['asc']-asc)>1 or abs(g['ow']-ow)>1: continue
            if keys and g['k'] not in keys: continue
            if lines and not lines(g): continue
            if wt and WL.get((g['k'],g['line'])) is not None and abs(WL[g['k'],g['line']]/wt-1)>.1: continue
            if wt and WL.get((g['k'],g['line'])) is None: continue
            s.G[g['c']].append(g)
            if g['next']: s.pair[g['c'],g['next'][0]].append(g['next'][1])
        s.m=np.median([v for l in s.pair.values() for v in l]); s.rs=collections.defaultdict(list); s.ls=collections.defaultdict(list)
        for (p,q),v in s.pair.items(): s.rs[p]+=v; s.ls[q]+=v
        s.best={}
    def glyph(s,c):
        if c in s.best: return s.best[c]
        G=s.G[c]
        if not G:
            t=s.wt; C=[(abs(WL[g['k'],g['line']]/t-1)+abs(g['asc']/s.asc-1)+abs(g['ow']/s.ow-1)*.5,n) for n,g in enumerate(GL) if g['c']==c and not g['light'] and g['asc']>15 and g['ow']>9 and (g['k'],g['line']) in WL]; C.sort(); q=GL[C[0][1]]; g,dy=q['al'].astype(np.float32),q['dy']; f=s.asc/q['asc']; print('other size:',c,q['k'],round(C[0][0],3),f); s.best[c]=(cv2.resize(g,(max(1,round(g.shape[1]*s.ow/q['ow'])),max(1,round(g.shape[0]*f))),interpolation=cv2.INTER_LINEAR),round(dy*f)); return s.best[c]
        H=int(np.median([g['al'].shape[0] for g in G])); W=int(np.median([g['al'].shape[1] for g in G])); C=[g for g in G if abs(g['al'].shape[0]-H)<=1 and abs(g['al'].shape[1]-W)<=1] or G
        C=C[:60]; T=np.stack([cv2.resize(g['al'].astype(np.float32),(W,H)) for g in C]); mean=T.mean(0); i=int(np.argmin(((T-mean)**2).sum((1,2)))); s.best[c]=(C[i]['al'].astype(np.float32),int(np.median([g['dy'] for g in C]))); return s.best[c]
    def gap(s,p,q):
        v=s.pair.get((p,q),[]); 
        if len(v)>=3: return float(np.median(v))
        return float(np.median(s.rs[p] or [s.m]))+float(np.median(s.ls[q] or [s.m]))-s.m
    def word(s,t,ink,track=0,yb=0):
        gs=[s.glyph(c) for c in t]; xs=[0.]
        for i in range(1,len(t)): xs.append(xs[-1]+gs[i-1][0].shape[1]+s.gap(t[i-1],t[i])+track)
        top=min(g[1] for g in gs); bot=max(g[1]+g[0].shape[0] for g in gs); W=int(round(xs[-1]))+gs[-1][0].shape[1]; al=np.zeros((bot-top,W),np.float32)
        for (g,dy),x in zip(gs,xs):
            x=int(round(x)); r=al[dy-top:dy-top+g.shape[0],x:x+g.shape[1]]; r[:]=np.maximum(r,g[:,:r.shape[1]])
        S=Sp(np.broadcast_to(np.asarray(ink,np.float32),al.shape+(3,)).copy(),al,0,yb+top); S.tag=t; return S
def layout(W,x0,x1,just,sp=None):
    """x positions for the words of a line"""
    tot=sum(w.w for w in W); n=len(W)-1
    if just and n: g=(x1-x0-tot)/n
    else: g=sp
    xs=[];x=x0
    for w in W: xs.append(x); x+=w.w+g
    return xs

PL={}
def plate(k):
    n=int(k[5:]); p='d1c' if k[3]=='1' and 5632<=n<=5642 else 'd1g' if k[3]=='1' else 'd2w' if n<=8868 else 'd2g'
    if p not in PL: 
        a=np.load(f'/tmp/m/plate_{p}.npy'); L=lum(a); ok=np.abs(L-cv2.medianBlur(L.astype(np.uint8),51).astype(np.float32))<22; ok=cv2.erode(ok.astype(np.uint8),np.ones((9,9),np.uint8))>0
        PL[p]=(a-1.8,ok)
    return PL[p]
def fill(a,k,box,f=4):
    """put clean parchment back, soft edges"""
    x0,y0,x1,y1=box; P,ok=plate(k); w=np.zeros((y1-y0,x1-x0),np.float32); w[f:-f,f:-f]=1; w=cv2.blur(w,(2*f-1,2*f-1))
    o=cv2.blur(ok[y0:y1,x0:x1].astype(np.float32),(7,7)); w=(w*o)[...,None]; r=a[y0:y1,x0:x1]; r[:]=r*(1-w)+P[y0:y1,x0:x1]*w
def glow(a,S):
    x0,y0=int(round(S.x))-14,int(round(S.y))-14; m=np.zeros((S.h+28,S.w+28),np.float32); m[14:-14,14:-14]=S.al; m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),2.6)*8; r=a[y0:y0+m.shape[0],x0:x0+m.shape[1]]; r[:]=np.minimum(r+m[...,None],np.maximum(r,250))
def track(S,t):
    """letter-space a word"""
    if t<=0 or S.tag.startswith('#'): return S
    r=runs(S.al,.15,1); n=len(r)-1; 
    if n<1: return S
    W=S.w+int(round(n*t)); al=np.zeros((S.h,W),np.float32); rgb=np.zeros((S.h,W,3),np.float32); rgb[:]=S.rgb[S.al>.5].mean(0) if (S.al>.5).any() else 0
    cut=[0]+[(r[i][1]+r[i+1][0])//2 for i in range(n)]+[S.w]
    for i in range(n+1): p,q=cut[i],cut[i+1]; o=int(round(i*t)); al[:,p+o:q+o]=S.al[:,p:q]; rgb[:,p+o:q+o]=S.rgb[:,p:q]
    T=Sp(rgb,al,S.x,S.y); T.tag=S.tag; return T
