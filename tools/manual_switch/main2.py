from main1 import *
import main1
def lab(k,W,base):
    T=[w for w in tsv(k) if w['y']<base-6<w['y']+w['h']]
    for s in W:
        c=s.x+s.w/2; m=[w for w in T if w['x']-3<=c<=w['x']+w['w']+3]; s.tag=m[0]['t'] if m else '?'
def getwords(a,k,bases,x0,x1,asc,gap=8,extra=()):
    """take the words of a paragraph off the page (page area becomes clean parchment)"""
    out=[]
    for b,xe in zip(bases,x1 if isinstance(x1,(list,tuple)) else [x1]*len(bases)):
        box=(x0,b-asc-4,xe,b+9); ic=[(d[2],d[3],d[4],d[5]) for n,d in tabs(k) if abs(d[3]+d[5]/2-(b-asc/2))<9]
        ic+=[e for e in extra if box[1]<=e[1]+e[3]/2<=box[3]]
        bg,W=split(a,box,gap=gap,icons=ic); lab(k,W,b)
        for s in W:
            for q in ic:
                if q in extra: 
                    if abs(s.x-q[0])<6: s.tag='#icon'
                elif abs(s.x-q[0])<8: s.tag='#R3'
            s.y-=b
        a[box[1]:box[3],box[0]:box[2]]=np.where(np.ones(bg.shape[:2],bool)[...,None],bg,0); out.append(W)
    e=max(x1) if isinstance(x1,(list,tuple)) else x1; fill(a,k,(x0-4,bases[0]-asc-6,e,bases[-1]+12)); return out
def wrap(W,width,sp,mn):
    L=[[]]; 
    for w in W:
        t=sum(q.w for q in L[-1])+w.w+mn*len(L[-1])
        if L[-1] and t>width: L.append([])
        L[-1].append(w)
    return L
def setpara(a,L,bases,x0,x1,sp,just):
    for i,(l,b) in enumerate(zip(L,bases)):
        j=just and i<len(L)-1; tot=sum(w.w for w in l)+sp*(len(l)-1)
        if j and len(l)>1:
            free=x1-x0-tot; let=sum(max(0,len(runs(w.al,.15,1))-1) for w in l if w.tag[0]!='#')
            if free/(len(l)-1)>.35*sp and let: t=min(3,(free-.75*sp*(len(l)-1))/let); l2=[track(w,t) for w in l]; tot2=sum(w.w for w in l2)+sp*(len(l)-1); j=(x1-x0-tot2)/(len(l)-1)<1.6*sp; l,tot=(l2,tot2) if j else (l,tot)
        xs=layout(l,x0,x1,j or tot>x1-x0,sp); P=[]
        for w,x in zip(l,xs): q=Sp(w.rgb,w.al,x,w.y+b); P.append(q); glow(a,q)
        for q in P: paste(a,q)
    assert len(L)<=len(bases),(len(L),len(bases))
def natural(Ls,x0):  # mean word space of the last (unjustified) line
    g=[l[i+1].x-l[i].x-l[i].w for l in Ls for i in range(len(l)-1)]; return float(np.median(g))
def fnt(k,asc,ow,y,**q): return Font(k[:4],asc,ow,wt=weight(k,*y),**q)
def inkcol(W): 
    c=np.concatenate([w.rgb[w.al>.95] for w in W if (w.al>.95).any()]); return np.median(c,0)
def report(k,L): print(k,[' '.join(w.tag for w in l) for l in L])
def ic(name,h,asc):   # icon as a word, centred on the capitals
    S=icon(name,h,0,-asc/2); S.tag='#'+name; return S
def replace(W,find,new):
    """find: list of tags; exact sequence"""
    t=[re.sub(r'\W','',w.tag) if w.tag[0]!='#' else w.tag for w in W]
    for i in range(len(t)-len(find)+1):
        if t[i:i+len(find)]==find: return W[:i]+new+W[i+len(find):]
    raise KeyError((find,t))
def squeeze(w,f):
    n=max(1,round(w.w*f)); w.al=cv2.resize(w.al.astype(np.float32),(n,w.h),interpolation=cv2.INTER_AREA); w.rgb=cv2.resize(w.rgb.astype(np.float32),(n,w.h),interpolation=cv2.INTER_AREA); w.w=n
def cutpic(a,b):
    x0,y0,x1,y1=b; s=a[y0:y1,x0:x1].copy(); sat=s.max(-1)-s.min(-1); hue=(s[...,0]-s[...,2]); m=(hue>85)&(s[...,1]<190); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.dilate(m,np.ones((5,5),np.uint8)); bg=bgfill(s,m,1,4)
    al=np.clip(np.abs(s-bg).sum(-1)/90,0,1)*m; A=np.maximum(al,1e-3)[...,None]; rgb=np.clip((s-(1-A)*bg)/A,0,255); a[y0:y1,x0:x1]=bg; xs=np.where(al.max(0)>.2)[0]; S=Sp(rgb[:,xs[0]:xs[-1]+1],al[:,xs[0]:xs[-1]+1],x0+xs[0],y0); S.tag='#sym'; return S
flat=lambda L:[w for l in L for w in l]
def dqh1_5626(a):
    k='dqh1_5626'; sym=cutpic(a,(428,276,520,334)); B=[237,277,317,357,397,437]; L=getwords(a,k,B,158,1052,23); sp=natural(L[-1:],0); W=flat(L); i=[w.tag for w in W].index('symbol).'); sym.y-=317; W.insert(i,sym); ink=inkcol(W); F=fnt(k,23,18,(230,440))
    rs=lambda:[F.word(t,ink) for t in('the','Right','Stick','Button')]
    W=replace(W,['#R3'],rs()); W=replace(W,['#R3'],rs()); M=wrap(W,1042-161,sp,sp*.9); report(k,M); setpara(a,M,B+[477],161,1042,sp,True)
def dqh1_5659(a):
    k='dqh1_5659'; B=[414,454,494]; L=getwords(a,k,B,158,1766,23); sp=natural(L,0); W=flat(L); F=fnt(k,23,18,(410,500))
    W=replace(W,['#R3'],[F.word(t,inkcol(W)) for t in('the','Right','Stick','Button')]); [squeeze(w,.965) for w in W]; M=wrap(W,1761-161,sp,sp*.72); report(k,M); print('sp',sp); setpara(a,M,B,161,1761,sp*.8,True)
def dqh2_8877(a):
    k='dqh2_8877'; B=[233,281,329,377,426,473]; L=getwords(a,k,B,158,[1075]*6,24); sp=natural(L,0); W=flat(L); ink=inkcol(W); F=fnt(k,24,19,(230,480))
    W=replace(W,['#R3'],[F.word(t,ink) for t in('the','Right','Stick','Button')]); W=replace(W,['#R3'],[F.word('it',ink)]); M=wrap(W,1048-161,sp,sp*.9); report(k,M); setpara(a,M,B,161,1048,sp,False)
def dqh2_8900(a):
    k='dqh2_8900'; B=[394,434,474]; L=getwords(a,k,B,158,1766,24); sp=natural(L,0); W=flat(L); F=fnt(k,24,17.5,(390,480))
    W=replace(W,['#R3'],[F.word(t,inkcol(W)) for t in('the','Right','Stick','Button')]); M=wrap(W,1761-161,sp,sp*.85); report(k,M); setpara(a,M,B,161,1761,sp,False)

def dqh1_5647(a):
    k='dqh1_5647'; b=[462,501,541,581,622]; L=getwords(a,k,b,158,1142,23); sp=natural(L,0); W=flat(L); report(k,L)
    W=replace(W,['the','touch','pad','button'],[ic('MINUS',26,23)]); M=wrap(W,1137-161,sp,sp*.9); report(k,M); setpara(a,M,b,161,1137,sp,True)
def bases(k,yr,x0,x1):
    c=collections.Counter()
    for g in GL:
        if g['k']==k and yr[0]<g['y']<yr[1] and x0<=g['x']<=x1 and not g['light']: c[g['y']]+=1
    o=[]
    for y in sorted(c): 
        if o and y-o[-1]<9: 
            if c[y]>c[o[-1]]: o[-1]=y
        else: o.append(y)
    return o
def dqh1_5654(a):
    k='dqh1_5654'; b=[563,595,627]; L=getwords(a,k,b,1385,1765,19); sp=natural(L,0); W=flat(L); report(k,L)
    W=replace(W,['the','touch','pad','button'],[ic('MINUS',23,18)]); M=wrap(W,1750-1389,sp,sp*.8); report(k,M); setpara(a,M,b,1389,1750,sp,True)
def dqh2_8894(a):
    k='dqh2_8894'; b=[459,490,522]; L=getwords(a,k,b,1385,1722,19,gap=6); sp=natural(L,0); W=flat(L); report(k,L)
    W=replace(W,['the','touch','pad','button'],[ic('MINUS',23,18)]); M=wrap(W,1700-1389,sp,sp*.9); report(k,M); setpara(a,M,b,1389,1700,sp,False)
def dqh1_5643(a):
    k='dqh1_5643'; b=[912]; L=getwords(a,k,b,185,700,22); sp=natural(L,0); W=L[0]; report(k,L); F=fnt(k,22,17,(870,920)); S=ic('MINUS',26,21); d=F.word('.',inkcol(W)); 
    x=W[0].x; W=replace(W,['the','touch','pad','button'],[S]); setpara(a,[W],b,x,1700,sp,False); xs=layout(W,x,1700,False,sp); paste(a,d,xs[-1]+S.w+3,d.y+b[0])
NOTE='Online multiplayer requires a linked Nintendo Account.'
URL={'dqh2_8890':(341,(200,360)),'dqh2_8904':(485,(265,430))}
def slashes(k,F,asc):
    b,(p,q)=URL[k]; t=load(k); bg,al,ink=layer(t[b-asc-4:b+9,p:q]); r=runs(al,.15,1); print('url runs',[(u+p,v+p) for u,v in r]); 
    i=next(i for i in range(len(r)) if al[:,r[i][0]:r[i][1]][:asc].any() and r[i][1]-r[i][0]<=5 and al[asc-6:asc-1,r[i][0]:r[i][1]].max()<.3 and i>2); u=r[i][0]; v=next(q for p_,q in r[i+1:] if q-p_>9); return al[:,u:v],-asc-4
def drawn_N(F):
    # the manual pages have no clean N of this size: drawn at 8x with the height of the A and the stroke of the l
    import cv2; [F.word(c,(0,0,0)) for c in 'AlN']; A,dy=F.best['A']; l=F.best['l'][0]; w0=F.best['N'][0].shape[1]; ys=np.where(A.max(1)>.5)[0]; y0,y1=float(ys.min()),float(ys.max()+1); sw=float(np.median(l[l.shape[0]//3:-l.shape[0]//3].sum(1))); Z=8; h=A.shape[0]; W=w0+2; x0,x1=1.,W-1.
    m=np.zeros((h*Z,W*Z),np.uint8); r=lambda p:cv2.fillPoly(m,[np.round(np.array(p)*Z).astype(np.int32)],255); r([(x0,y0),(x0+sw,y0),(x0+sw,y1),(x0,y1)]); r([(x1-sw,y0),(x1,y0),(x1,y1),(x1-sw,y1)]); d=sw*1.12; r([(x0,y0),(x0+d,y0),(x1,y1),(x1-d,y1)])
    F.best['N']=((m.reshape(h,Z,W,Z).mean((1,3))/255).astype(np.float32),dy); print('N drawn: height',y1-y0,'stroke',round(sw,2),'width',W-2)
def note(a,k,b,x0,x1,xe,asc,ow,yr,text,just,mn=.9,track=0):
    L=getwords(a,k,b,158,xe,asc+1); st=[w for w in L[0]][0]; ink=inkcol(flat(L)); F=fnt(k,asc,ow,yr); sp=min(natural(L,0),14)
    star=F.word('*',ink); W=[]
    if 'N' in text: drawn_N(F)
    for t in text.split():
        if '://' in t: F.best['§']=slashes('dqh2_8904',F,24); t=t.replace('://','§')
        W.append(F.word(t,ink,track))
    M=wrap(W,x1-x0,sp,sp*mn); report(k,M); paste(a,star,161,star.y+b[0]); setpara(a,M,b,x0,x1,sp,just)
def dqh2_8890(a):
    note(a,'dqh2_8890',[262,301,341],173,1745,1790,23,16,(255,345),NOTE,False)
    note(a,'dqh2_8890',[717],173,1745,1100,23,16,(255,345),'Logging in is not required for solo play.',False)
def dqh2_8904(a): note(a,'dqh2_8904',[353,397,441,485],175,1259,1285,24,16,(345,445),NOTE,True,track=.4)
def dqh2_8882(a):
    # clean title bar: middle value of the bars of all pages of this design
    y0,y1,x0,x1=95,165,300,1620; T=np.stack([np.asarray(Image.open(f'/tmp/m/{d}/dqh2_{e}.png').convert('RGB'))[y0:y1,x0:x1] for e in range(8872,8908) for d in('en','jp')]).astype(np.float32)
    for t in T: t[cv2.dilate((lum(t)>165).astype(np.uint8),np.ones((17,17),np.uint8))>0]=np.nan
    B=np.nanmedian(T,0); print('bar gaps',int(np.isnan(B).sum())); B=np.nan_to_num(B,nan=90.)
    s=a[y0:y1,x0:x1].copy(); D=np.abs(s-B).sum(-1); al=np.clip((D-24)/60,0,1); al=cv2.morphologyEx((al>0).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))*al; A=np.maximum(al,1e-3)[...,None]; rgb=np.clip((s-(1-A)*B)/A,0,255)
    a[y0:y1,x0:x1]=B; X=lambda p,q:Sp(rgb[:,p-x0:q-x0],al[:,p-x0:q-x0],p,y0)
    lum_=lum(s); print([(p+x0,q+x0) for p,q in runs((lum_>235).astype(np.float32),.5,2)])
    lt=X(500,922); rt=X(1184,1450); S=icon('PLUS',46,0,0); cut=272; cy=139; d=(cut-(S.w+4+14))//2; paste(a,lt,lt.x+d); S.x=922+d+3; paste(a,S,S.x,cy-S.h//2); paste(a,rt,rt.x-(cut-(S.w+18)-d))
def dqh1_5663(a):
    J=np.asarray(Image.open('/tmp/m/jp/dqh1_5663.png').convert('RGB')).astype(np.float32); E=np.asarray(Image.open('/tmp/m/en/dqh2_8909.png').convert('RGB')).astype(np.float32); a[:]=J
    for (x0,y0,x1,y1) in ((236,166,1440,438),(212,450,1720,640)):
        s=a[y0:y1,x0:x1]; L=lum(s); c=cv2.morphologyEx(L.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61),np.uint8)).astype(np.float32); m=(c-L)>26; s[:]=bgfill(s,m,3,5)
    P,ok=plate('dqh1_5663'); 
    fill(a,'dqh1_5663',(150,192,1448,440)); fill(a,'dqh1_5663',(150,450,1780,700))
    for (x0,y0,x1,y1) in ((222,152,1702,158),(222,442,1702,449),(222,152,229,449),(1696,152,1702,449)):   # the frame
        a[y0:y1,x0:x1]=J[y0:y1,x0:x1]
    dx,dy=2,-50
    for (x0,y0,x1,y1) in ((234,216,1440,490),(205,500,1720,800)):
        e=E[y0:y1,x0:x1]; L=lum(e); c=cv2.blur(cv2.morphologyEx(L.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)).astype(np.float32),(9,9)); al=np.clip((c-L-10)/(c-10-28),0,1); r=a[y0+dy:y1+dy,x0+dx:x1+dx]; r[:]=r*(1-al[...,None])+np.array([35,24,21],np.float32)*al[...,None]
def title8882(a):
    T=dqh2_8882_w(a)
if __name__=='__main__':
    P=sys.argv[1:] or ['dqh1_5626','dqh1_5659','dqh2_8877','dqh2_8900','dqh1_5647','dqh1_5654','dqh2_8894','dqh1_5643','dqh2_8890','dqh2_8904','dqh2_8882','dqh1_5663']
    for k in P:
        a=page(k); globals()[k](a); save(k,a)
