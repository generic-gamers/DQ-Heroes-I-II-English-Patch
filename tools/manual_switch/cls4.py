from cls2 import *
# real examples picked from the sheet by (row,col)
ex={'tri':[(0,0),(3,7),(5,20)],'sq':[(0,1),(1,6),(4,37),(4,39),(8,7),(9,0)],'cir':[(0,3),(2,7),(9,17)],'x':[(0,4),(2,6),(9,18)]}
T={s:np.mean([I[r*40+c][2] for r,c in l],0) for s,l in ex.items()}
let=[c for c in C if c[4]>.85 and c[5]>.75]; T['o']=np.mean([c[2] for c in let],0)
M=RR<.97
def cc(a,b): a=a[M]-a[M].mean(); b=b[M]-b[M].mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-9))
R=[]
for k,d,n,an,ce,mi in C:
    s={q:cc(n,t) for q,t in T.items()}; b=max(s,key=s.get)
    if b!='o' : R.append((s[b],b,k,d))
R.sort(key=lambda r:(r[1],-r[0])); print(collections.Counter(r[1] for r in R)); pickle.dump(R,open('disc.pkl','wb'))
S=Image.new('RGB',(1760,(len(R)//40+8)*52),(90,90,200)); dr=ImageDraw.Draw(S); i=0; last=''
for sc,b,k,d in R:
    if b!=last: i=(i//40+1)*40 if i else 0; last=b
    S.paste(Image.open(f'en/{k}.png').convert('RGB').crop((d[2]-4,d[3]-4,d[2]+d[4]+4,d[3]+d[5]+4)),(i%40*44,i//40*52)); dr.text((i%40*44,i//40*52+39),f'{sc:.2f}',fill='white'); i+=1
S.crop((0,0,1760,(i//40+1)*52)).save('r.png')
