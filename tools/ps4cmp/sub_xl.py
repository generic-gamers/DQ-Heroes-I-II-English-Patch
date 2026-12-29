import sys; sys.path.insert(0,'/tmp/w/ps4cmp')
from win import *
import openpyxl; from openpyxl.styles import Font,Alignment,PatternFill
from mkevents import D2
print('@')
T='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/'
EV=json.load(open(T+'translation/ps4_subtitle_events_v123.json')); f=T+'docs/PS4_Text_Changes_v1.23.xlsx'; wb=openpyxl.load_workbook(f)
rd=lambda t: re.sub(r'\\e(F4|C.|R|M.|P.)','',n(t)); tm=lambda s:'%d:%04.1f'%(s//3600,s%3600/60)
D2.update({21:'EV18',23:'EV20',25:'EV22',27:'EV25',28:'EV28 or EV29',30:'EV42'})
ws=wb['Changed lines']; ids={c.value:c.row for c in ws['A']}; rows=[]; J={r[0]:r for r in OLD}
import statistics
for g in('I','II'):
    S,P,R,E,cur,al,sk=state(g); ev={e['ps4']:e for e in EV['/dqh1/' if g=='I' else '/dqh2/']}
    inplace={1428:1405,1890:1863,190:183}; mv=lambda m:('mv%03d'%m if g=='I' else D2[m])
    want=[x for x in sk if key(P[x]) and x not in(233,1675)]
    for x in want:
        prev=next(n(P[i]) for i in range(x-1,-1,-1) if key(P[i])); m,fl=E[x][2],E[x][3]; who={255:'both',0:'male hero',1:'female hero'}[fl]
        if x in ev: st='Added'; t=tm(ev[x]['start']); fi=ev[x]['file']
        elif g=='II' and x in inplace: st='Added in an existing row'; t=tm(R[inplace[x]][0]); fi=mv(m)
        else: st='Never shown on the PS4 (no display time)'; t='-'; fi=mv(m)
        rows.append([g,rd(P[x]),st,fi,tm(E[x][0]) if E[x][1]>E[x][0] else '-',t,who,rd(prev)])
    d=[abs(R[int(S[j][7])][0]-E[al[j]][0])/60 for j in al if E[al[j]][1]>E[al[j]][0] and R[int(S[j][7])][2]==E[al[j]][2]]
    print(g,'start time difference Switch/PS4 English: median %.2f s, over 0.5 s: %d, over 1 s: %d of %d'%(statistics.median(d),sum(x>.5 for x in d),sum(x>1 for x in d),len(d)))
    for i,p in ({229:233,1661:1676} if g=='I' else {182:189,183:190,1405:1428,1863:1890}).items():
        tt=cur[i][0]
        if tt in ids: ws.cell(ids[tt],6).value=rd(P[p])
        else: ws.append([tt,g,'Cutscene subtitle',cur[i][2].replace('\u3000',' '),rd(cur[i][1]),rd(P[p])])
i=wb.sheetnames.index('PS4 lines with no Switch row'); wb.remove(wb['PS4 lines with no Switch row']); w=wb.create_sheet('The 36 extra PS4 lines',i)
w.append(['Game','PS4 line','Result','Movie','PS4 time','Switch time','Shown for','PS4 line before it'])
for r in rows: w.append(r)
for s in (ws,w):
    for c in s[1]: c.font=Font(name='Arial',bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F3864')
    for row in s.iter_rows(min_row=2):
        for c in row: c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
    s.freeze_panes='A2'; s.auto_filter.ref=s.dimensions
for k,x in enumerate([7,48,30,13,10,12,13,60]): w.column_dimensions['ABCDEFGH'[k]].width=x
wb.save(f); print(len(rows),collections.Counter(r[2] for r in rows),'changed-lines rows',ws.max_row-1)
for r in rows: print(' | '.join(r[:6]))
