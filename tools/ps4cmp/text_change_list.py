import sys,pickle,collections; sys.path.insert(0,'/tmp/w/ps4cmp')
from full2 import *
import openpyxl; from openpyxl.styles import Font,Alignment,PatternFill
print('@')
pin,why,was=pickle.load(open('/tmp/w/ps4cmp/pin.pkl','rb')); O={r[0]:r for r in OLD}
ad=pickle.load(open('/tmp/w/ps4cmp/alldiff.pkl','rb'))
sw={'TT-03953','TT-17230','TT-17232','TT-18751','TT-19945','TT-20272','TT-20276','TT-21570','TT-21571','TT-21875','TT-21879','TT-26730','TT-26733','TT-26734','TT-19122','TT-19320','TT-19568'}
rest=[x for x in ad if x[0] not in pin and x[0] not in sw]; print('name/number code rows',len(rest),[x[0] for x in rest])
import re as _r
def rd(t): 
    t=n(t); return _r.sub(r'\\e(F4|C.|R|M.|P.)','',t).replace('\\eI651','(name)').replace('\\eI8M1','(name)')
wb=openpyxl.Workbook()
def sheet(ws,head,rows,w):
    ws.append(head)
    for r in rows: ws.append(r)
    for c in ws[1]: c.font=Font(name='Arial',bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F3864')
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,x in enumerate(w): ws.column_dimensions['ABCDEFG'[i]].width=x
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
G=lambda i:'I' if O[i][1]=='DQ Heroes' else 'II'
ch=sorted(i for i in pin if why[i]!='pinned')
ws=wb.active; ws.title='Changed lines'
K={'subtitle':'Cutscene subtitle','table':'Other text','same Japanese':'Other text (official line for the same Japanese)'}
sheet(ws,['ID','Game','Where','Japanese','Before','Now'],[[i,G(i),K.get(why[i],'Switch-only line, own translation'),(O[i][11]or'').replace('\u3000',' '),rd(was[i]),rd(pin[i][0])] for i in ch],[11,7,22,44,52,60])
from gen import final
rows=[]
for g,e in (('DQ Heroes','101'),('DQ Heroes II','917')):
    S,P,KK,F,carry,al,sk,own,c,groups,T,prob=final(g,e)
    inv={a:j for j,a in al.items()}
    for i in sk:
        if KK[i] and i!=1675:
            a=max(x for x in inv if x<i); b=min(x for x in inv if x>i)
            j,k=inv[a],inv[b]; f=lambda j:rd(c.get(j,T[j]))
            shown=KK[i] in ''.join(re.sub(r'[^a-z0-9]+','',(f(x)).lower()) for x in range(max(0,j-1),min(len(S),k+2)))
            if g=='DQ Heroes' and i==233: continue
            rows.append(['I' if g=='DQ Heroes' else 'II',rd(P[i]),f(j),f(k)]); 
print('PS4 lines without Switch row',len(rows),collections.Counter(r[0] for r in rows))
sheet(wb.create_sheet('PS4 lines with no Switch row'),['Game','PS4 line','Line before it','Line after it'],rows,[7,50,60,60])
sheet(wb.create_sheet('Names or amounts missing'),['ID','Game','Japanese','Patch text (unchanged)','PS4 text with its name codes'],[[x[0],G(x[0]),x[8],x[9],n(x[10])] for x in rest],[11,7,44,52,70])
np=['TT-13524','TT-14322','TT-14525','TT-14827','TT-14998']
sheet(wb.create_sheet('Empty on the PS4'),['ID','Game','Japanese','Patch text (unchanged)'],[[i,G(i),(O[i][11]or'').replace('\u3000',' '),rd(fe(O[i])[0])] for i in np],[11,7,44,52])
p='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/docs/PS4_Text_Changes_v1.23.xlsx'; wb.save(p); print(len(ch),collections.Counter(why[i] for i in ch))
for r in rows: print(r[0],r[1])
