import sys,openpyxl,collections,re; sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); sys.dont_write_bytecode=True
from name_forms import *
R='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/'
wb=openpyxl.load_workbook(R+'docs/PS4_Text_Changes_v1.23.xlsx',read_only=True)
T={}
for s in openpyxl.load_workbook('/mnt/attach/outputs/DQ_Heroes_I-II_Translation_Table.xlsx',read_only=True):
    for r in s.iter_rows(values_only=True):
        if r and str(r[0]).startswith('TT-'): T[r[0]]=(r[1],str(r[5]),r[7],str(r[11] or ''),str(r[12] or ''))
L=[]
for r in list(wb['Names or amounts missing'].iter_rows(values_only=True))[1:]: L.append((r[0],r[4]))
for r in list(wb['Articles and plurals'].iter_rows(values_only=True))[1:]: L.append((r[0],r[4]))
ORDER={'TT-18967':{'A1':0,'F1':1},'TT-19244':{'41':0,'61':1,'%s0':1},'TT-19498':{'61':0,'%s0':0},'TT-19354':{'%0':0,'P1':0}}
fo={'/dqh1/':load_forms('/dqh1/'),'/dqh2/':load_forms('/dqh2/')}
if __name__=='__main__':
    ok=[];bad=collections.defaultdict(list); noarg=[]
    for tt,en in L:
        g,e,row,jp,_=T[tt]; pre='/dqh1/' if g=='DQ Heroes' else '/dqh2/'
        if not jp_args(jp): noarg.append((tt,e,en[:70].replace('\n',' '))); continue
        m,p=encode(en,jp,ORDER.get(tt))
        if p: bad[tuple(p)].append((tt,jp.replace('\n',' ')[:60],en.replace('\n',' ')[:110])); continue
        a=jp_args(jp); S={'/dqh1/':['platinum sword','cellar doors','iron broadsword'],'/dqh2/':['iron fans','orb of evasion','iron nails']}[pre]
        si=iter(S); mk=lambda n:[next(it) if c=='s' else n for it in [iter(S*3)] for c in a]
        ok.append(tt); print(tt,'|',render(m,mk(1),fo[pre]).replace('\n',' ')); 
        if '5' in ''.join(re.findall('\x05(.)',m)): print('         |',render(m,mk(3),fo[pre]).replace('\n',' '))
    print('OK',len(ok),'no argument in the call',len(noarg)); 
    for k,v in bad.items(): print('PROBLEM',k,len(v),v[:4])
    print(noarg)
