import re,sys,types,pickle,collections
T='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/'
s=open(T+'assemble_text.py').read(); s=s[s.index('OVR={}'):s.index('IDX=collections')]
ns=dict(os=__import__('os'),re=re,json=__import__('json'),collections=collections,TRANSLATION='/mnt/attach/outputs/DQHeroes-I-II-English-Patch/translation')
exec(s,ns); ns['PS4EXACT']={}; fe=ns['final_english']   # baseline = texts before the PS4 pin
ROWS=pickle.load(open('/tmp/w/tt_rows.pkl','rb'))[1:]
FINAL={r[0]:fe(r)[0] for r in ROWS}
def n(t):
    if t is None: return ''
    t=t.replace('\x1b','\\e').replace('\r','')
    for a,b in(('\\eFG','!'),('\\eFH','?'),('\\eFI',':'),('\\eMV','--'),('\\eMU','--'),('—','--'),('–','-'),('’',"'"),('‘',"'"),('“','"'),('”','"')): t=t.replace(a,b)
    return re.sub(r'\s+',' ',t).strip()
def bare(t): return re.sub(r'\\e[A-Z][0-9A-Z](R1)?','',n(t))
