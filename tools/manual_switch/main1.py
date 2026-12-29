from build import *
SPECIAL={'dqh1_5626','dqh1_5659','dqh2_8877','dqh2_8900','dqh1_5647'}      # paragraphs set anew in main2
SIZE=lambda d: 22 if d<=20 else 24 if d<=22 else 26 if d<=23 else 28 if d<=27 else 30
LOG=[]
def do_discs(k,a,skip=()):
    out=[]
    for b,d in discs(k):
        x,y,w,h=d[2:6]; cx,cy=x+w/2,y+h/2
        if any(q[0]<=cx<=q[2] and q[1]<=cy<=q[3] for q in SHOTS.get(k,[])): continue
        p=5; s=a[y-p:y+h+p,x-p:x+w+p]; yy,xx=np.mgrid[:s.shape[0],:s.shape[1]]; m=np.hypot(xx-(p+(w-1)/2),yy-(p+(h-1)/2))<max(w,h)/2+1.3
        s[:]=bgfill(s,m,0,3); nm='A' if b=='x' and (k,x,y) in USE else MAP[b]; S=icon(nm,SIZE(max(w,h)),cx-.0,cy); paste(a,S); out.append((S.x,S.y,S.w,S.h)); LOG.append((k,b,nm,int(cx),int(cy)))
    return out
SHOTS={'dqh2_8873':[(1300,760,1700,960)],'dqh1_5631':[],'dqh1_5622':[]}
# x that means 'use': A on the Switch (checked on the Japanese pages); x that means jump / recover / 4th ability stays B
USE={('dqh1_5631',1032,472),('dqh1_5654',753,984),('dqh1_5658',725,432),('dqh1_5661',630,873),('dqh2_8894',1259,840),('dqh2_8902',598,814)}
def rects(k):   # icon areas that must move as pictures
    return []
def line_words(k,ty,th):
    c=ty+th/2; W=[w for w in tsv(k) if w['y']-3<c<w['y']+w['h']+3 and w['h']<60 and w['conf']>=0]
    return sorted(W,key=lambda w:w['x'])
def chunk(k,tx,ty,tw,th,lim=45):
    x0,x1=tx,tx+tw; W=[(w['x'],w['x']+w['w']) for w in line_words(k,ty,th)]+[(d[2],d[2]+d[4]) for b,d in discs(k) if abs(d[3]+d[5]/2-ty-th/2)<8]+[(d[2],d[2]+d[4]) for n,d in tabs(k) if abs(d[3]+d[5]/2-ty-th/2)<8]
    ch=True
    while ch:
        ch=False
        for p,q in W:
            if q>x1 and p<x1+lim: x1=q; ch=True
            if p<x0 and q>x0-lim: x0=p; ch=True
    return int(x0)-2,int(x1)+3
def end_of(k,x0,y,h):
    W=[w for w in line_words(k,y,h) if w['x']>=x0-8]; 
    if not W: return None
    e=None
    for w in W:
        if e is None or w['x']<e+45: e=w['x']+w['w']
    return e
def do_tabs(k,a,ic):
    T=[(n,d) for n,d in tabs(k) if n!='R3']; rows=collections.defaultdict(list)
    for n,d in T: rows[next((r for r in rows if abs(r-d[3])<6),d[3])].append((n,d))
    for r,L in rows.items():
        L.sort(key=lambda t:t[1][2])
        # separate chunks on the same row (table columns)
        n,d=L[0]; tx,ty,tw,th=d[2:6]; light=d[1]=='light'; cap=th<=21 and k[:4]=='dqh1' and not light and k!='dqh1_5661'
        x0,x1=chunk(k,tx,ty,tw,th,30 if cap else 45)
        if (k,ty)==('dqh2_8876',975): x1=1150
        if cap: x0=tx; x1=max([q[2]+q[4] for b,q in discs(k) if abs(q[3]+q[5]/2-ty-th/2)<8 and tx<q[2]<tx+110],default=tx+tw)+3
        y0,y1=ty-5,ty+th+(5 if cap else 8)
        just=k=='dqh1_5624' or k=='dqh1_5650'
        if k=='dqh1_5650': y1=ty+th+4
        if not cap:
            pit=[]
            for dy in (-1,1):
                for P in (36,38,40,42,44,46,48,28,30,32,34): 
                    e=end_of(k,x0,ty+dy*P,th)
                    if e and abs(e-x1)<=6: just=True
            me=x1
        bg,s,m=clean(a,(x0-6,y0,x1+8,y1),light)
        X0=x0-6
        # pieces: tab boxes and the ink runs between them
        items=[]; last=X0
        tb=[(q[2],q[2]+q[4],nn) for nn,q in L]
        mm=m.copy()
        for ix,iy,iw,ih in ic:
            if y0<=iy+ih/2<=y1 and X0<=ix<x1:
                yy,xx=np.mgrid[y0:y1,X0:X0+m.shape[1]]; e=((xx-(ix+(iw-1)/2))/(iw/2+.6))**2+((yy-(iy+(ih-1)/2))/(ih/2+.6))**2<=1; mm|=e
        for p,q,_ in tb: mm[:,max(0,p-X0-2):q-X0+2]=False
        md=cv2.dilate(mm.astype(np.uint8),np.ones((3,3),np.uint8))>0
        bg2=bgfill(a[y0-0:y1,X0:X0+m.shape[1]],mm|np.isin(np.arange(m.shape[1]),[c for p,q,_ in tb for c in range(max(0,p-X0-1),q-X0+1)])[None,:]&(np.abs(np.arange(y0,y1)-(ty+th/2))<th/2+2)[:,None],2)
        if k=='dqh1_5632' and not cap:   # sword under the text: clean artwork from the Japanese page
            jp=np.asarray(Image.open('/tmp/m/jp/dqh1_5632.png').convert('RGB')).astype(np.float32)[y0:y1,X0:X0+m.shape[1]]; lj=lum(jp); jm=cv2.dilate((lj<120).astype(np.uint8),np.ones((5,5),np.uint8))>0; xx=np.arange(m.shape[1])[None,:]+X0
            use=(~jm)&(xx>960); bg2=np.where(use[...,None],jp,bg2)
        ink=8. if not light else 250.; Bl,Ll=lum(bg2),lum(s); al=np.clip((Bl-Ll)/(Bl-ink),0,1)*md
        for ix,iy,iw,ih in ic:
            if y0<=iy+ih/2<=y1 and X0<=ix<x1:
                yy,xx=np.mgrid[y0:y1,X0:X0+m.shape[1]]; e=np.hypot((xx-(ix+(iw-1)/2))/(iw/2),(yy-(iy+(ih-1)/2))/(ih/2)); al=np.maximum(al,np.clip((1.06-e)*8,0,1))
        al[al<.05]=0; A=np.maximum(al,1e-3)[...,None]; rgb=np.clip((s-(1-A)*bg2)/A,0,255)
        for p,q in runs(al,.15,7): items.append(Sp(rgb[:,p:q],al[:,p:q],X0+p,y0))
        old=[(i.x,i.x+i.w,i) for i in items]+[(p,q,nn) for p,q,nn in tb]; old.sort(key=lambda t:t[0])
        new=[]; slack=0
        for p,q,o in old:
            if isinstance(o,str): S=icon(MAP[o],25 if k=='dqh1_5650' else 22 if th<=21 else 25 if th<=23 else 28,cy=ty+th/2); new.append(S); slack+=(q-p)-S.w; LOG.append((k,o,MAP[o],p,ty))
            else: new.append(o)
        gaps=[old[i+1][0]-old[i][1] for i in range(len(old)-1)]; wg=[i for i,g in enumerate(gaps) if g>=7]
        if just and wg:
            if k in('dqh1_5632','dqh2_8851'): wg=[i for i in wg if old[i+1][0]<=tb[-1][0]]
            add=slack/len(wg); cum=np.zeros(len(gaps)); cum[wg]=add; gaps=[g+c for g,c in zip(gaps,cum)]
        x=old[0][0]; a[y0:y1,X0:X0+m.shape[1]]=np.where(((al>0)|cv2.dilate((mm).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)|np.isin(np.arange(m.shape[1]),[c for p,q,_ in tb for c in range(max(0,p-X0-3),q-X0+3)])[None,:])[...,None],bg2,a[y0:y1,X0:X0+m.shape[1]])
        for i,S in enumerate(new):
            paste(a,S,x); 
            if i<len(gaps): x+=S.w+gaps[i]
        LOG.append((k,'line','just' if just else 'left',x0,x1,ty))
def page(k):
    a=load(k); ic=do_discs(k,a)
    if k not in SPECIAL: do_tabs(k,a,ic)
    return a
def save(k,a): 
    o=np.asarray(Image.open(f'/tmp/m/en/{k}.png').convert('RGBA')).copy(); o[...,:3]=np.clip(np.rint(a),0,255); Image.fromarray(o).save(f'/tmp/m/out/{k}.png')
if __name__=='__main__':
    ks=sorted({r[2] for r in R}|{k for i in range(5) for k,d in cl[i][1]})
    if len(sys.argv)>1: ks=sys.argv[1:]
    for k in ks: save(k,page(k))
    pickle.dump(LOG,open('/tmp/m/log1.pkl','wb')); print(len(ks),len(LOG)); print([l for l in LOG if l[1]=='line' and not(l[0][:4]=='dqh1' and l[4]-l[3]<130)])
