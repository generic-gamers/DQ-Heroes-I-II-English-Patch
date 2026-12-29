import pickle,sys; sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'); sys.dont_write_bytecode=True
import name_forms as NF, textbuild as T
g=T.GAME['/dqh1/']; F=NF.load_forms('/dqh1/'); A={r[0]:r for r in pickle.load(open('/tmp/w/trial_new/build/text_aud.pkl','rb'))}
M=pickle.load(open('/tmp/w/trial_new/build/name_messages.pkl','rb')); n=0
for tt,p,e,tno,ri,ci,b,args,sw,cap in M:
    if p!='/dqh1/': continue
    r=A[tt]; msg='\x02!'+b[2:].decode('cp932').replace('\x1b','\\e'); lim=(b[1]-0x21)*10
    names=['platinum sword' if c=='s' else 3 for c in args]
    try: s=NF.render(msg,names,F,('Lazarel',0),0)
    except Exception as x: print('ERR',tt,x); continue
    s=s.rstrip()
    k=(NF.lines(s,lim,g['w']) if lim else s).count('\n')+1; jl=r[7].count('\n')+1
    k2=NF.lines(s,930,g['w']).count('\n')+1
    if k>max(jl,cap or 1): n+=1; print(tt,ri,'kind',r[6],'cap',cap,'jp lines',jl,'lim',lim,'lines',k,'at 930:',k2,'JP w',round(max(T.width(l,g) for l in r[7].split('\n'))),'|',s[:110].replace('\n','/'))
print(n)
