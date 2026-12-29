import pickle,math,re,collections,bisect
S,P=pickle.load(open('feat.pkl','rb')); rm=pickle.load(open('rowmap.pkl','rb'))
def ns(c):
    r=collections.Counter()
    for k,v in c.items():
        if k[0]=='i': 
            r[('i',rm.get(k[1],k[1]))]+=v
        else: r[k]+=v
    return r
S=[(f,v,ns(c)) for f,v,c in S]
df=collections.Counter()
for L in (S,P):
    for f,v,c in L:
        for k in c: df[k]+=1
N=len(S)+len(P)
w=lambda k: math.log(N/df[k])
def score(a,b):
    A,B=a[2],b[2]
    num=sum(w(k) for k in A if k in B); den=(sum(w(k) for k in A)+sum(w(k) for k in B))/2+1.5
    na=sum(1 for x in a[1] if x[1]=='B'); nb=sum(1 for x in b[1] if x[1]=='B')
    return num/den*2-0.02*abs(na-nb)-0.25
n,m=len(S),len(P)
D=[[0]*(m+1) for _ in range(n+1)]; T=[[0]*(m+1) for _ in range(n+1)]
for i in range(1,n+1):
    for j in range(1,m+1):
        o=[(D[i-1][j-1]+score(S[i-1],P[j-1]),0),(D[i-1][j],1),(D[i][j-1],2)]
        D[i][j],T[i][j]=max(o)
i,j=n,m; al=[]
while i and j:
    t=T[i][j]
    if t==0: al.append((i-1,j-1,score(S[i-1],P[j-1])+0.25)); i-=1;j-=1
    elif t==1: i-=1
    else: j-=1
al.reverse()
print(len(al),'pairs; strong',sum(1 for x in al if x[2]>0.8))
pickle.dump([(S[i][0],P[j][0],s) for i,j,s in al],open('align.pkl','wb'))
