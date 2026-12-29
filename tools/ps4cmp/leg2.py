import sys,json; sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); sys.dont_write_bytecode=True
import textbuild as t; from textbuild import wrap,width
R='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation/'; X=json.load(open(R+'ps4_exact_v123.json')); out={}
for g,first,rows,em in (('/dqh1/','TT-02820',list(range(2820,2832)),30.4),('/dqh2/','TT-19953',list(range(19953,19965)),31.9),('/dqh2/','TT-19965',list(range(19965,19971)),23.9)):
    G=t.GAME[g]; s=X[first][0]; L=[]
    for k,p in enumerate(s.split('\n\n')):
        if first=='TT-19965': L+=[None]*(3*k-len(L))      # rows 1238-1240 and 1242-1244: the game leaves a gap between the two halves
        elif k: L.append(None)
        if g=='/dqh2/':
            q=p.replace('\nhttp','\x00http').replace('\n',' ').split('\x00')
        else: q=p.split('\n')
        for z in q: L+=wrap(z,G,em*G['em']).split('\n')
    assert len(L)<=len(rows),(first,len(L)); L+=[None]*(len(rows)-len(L))
    j=' '.join(x for x in L if x); assert j.split()==s.split(),first      # not one word changed
    for i,l in zip(rows,L): out['TT-%05d'%i]=l or ''
json.dump(out,open(R+'ps4_notice_rows_v123.json','w'),ensure_ascii=False,indent=0)
for k,v in out.items(): print(k,v)
