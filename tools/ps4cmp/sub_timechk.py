from win import *
print('@')
for g in('I','II'):
    S,P,R,E,cur,al,sk=state(g)
    un=[(i,n(P[i])) for i in range(len(E)) if key(P[i]) and not(E[i][2]<50 and E[i][1]>E[i][0])]
    print('##',g,'PS4 lines with text but never shown:',len(un)); print(un)
    bad=[]
    for i in sorted(cur):
        r=R[i]; 
        if not(r[2]<50 and r[1]>r[0]): continue
        f=key(cur[i][1]); 
        if not f: continue
        ov=[]
        for x,q in enumerate(E):
            if q[2]==r[2] and q[1]>q[0] and (q[3]==r[3] or 255 in(q[3],r[3])) and key(P[x]):
                o=min(q[1],r[1])-max(q[0],r[0]); ov.append((o,x))
        near=[x for o,x in ov if o>-60]
        best=max(ov)[1] if ov else None
        hit=[x for x in near if f in key(P[x]) or key(P[x]) in f]
        joined=''.join(key(P[x]) for x in sorted(near))
        ov2=max([o for o,x in ov if x in hit],default=-999)
        if not hit and f not in joined or ov2<=0 and max(ov)[0]>0 and f not in joined: bad.append((i,cur[i],r,best,max(ov)[0],ov2))
    print('rows whose text is not on screen on the PS4 at that time:',len(bad))
    for i,c,r,b,o,o2 in bad: print(i,c[0],r[0],r[1],r[2],r[3],c[2].replace('\u3000',' ').replace('\n',' ')[:24],'|',n(c[1])[:70],'|| PS4',b,E[b][:2],n(P[b])[:70],o,o2)
