import sys,os,pickle
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); sys.dont_write_bytecode=True
import assemble_text as A
pin,why,was=pickle.load(open('/tmp/w/ps4cmp/pin.pkl','rb'))
for e in A.C['/dqh2/']: A.build_entry('/dqh2/',e)
L={x[0]:x[-1] for x in A.LOG}; print('strings',len(A.LOG),'problems',len(A.PROB),A.PROB[:3])
R={r[0]:r for r in A.ROWS}
for i in pin:
    if R[i][1]=='DQ Heroes':
        t,rd=A.final_english(R[i]); s,p=(t,[]) if rd else A.codes.convert(t,R[i][11]); assert not p,(i,p)
        if str(R[i][5])=='101': s=A.wrap_subtitle(s,A.GAME['/dqh1/'],A.SUBLIM['/dqh1/'])
        A.to_game(s,A.GAME['/dqh1/']['enc']); L[i]=s
print('pinned rows missing from output',[i for i in pin if i not in L])
g2=A.GAME['/dqh2/'];g1=A.GAME['/dqh1/']; import collections
def ln(i): return L[i].count('\n')+1
sub=[i for i in pin if why[i]=='subtitle']
print('lines per changed subtitle',collections.Counter((R[i][1],ln(i)) for i in sub))
print('lines all DQH2 subtitles',collections.Counter(ln(i) for i in L if i in R and R[i][1]=='DQ Heroes II' and str(R[i][5])=='917'))
print('3-line ones',[(i,L[i]) for i in sub if ln(i)>=3][:8])
print('widest',max(max(A.width(x,g1 if R[i][1]=='DQ Heroes' else g2) for x in L[i].split('\n')) for i in sub),A.SUBLIM)
pickle.dump(L,open(os.environ['DQH_WORK']+'/L.pkl','wb'))
