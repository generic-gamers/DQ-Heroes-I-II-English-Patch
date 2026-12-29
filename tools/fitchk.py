# usage: python3 fitchk.py edits.json  -> checks each id's text against its box (cap lines at the widest wrap width)
import sys,os,json,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from config import *
from textbuild import width,wrap,GAME
A={a[0]:a for a in pickle.load(open(os.path.join(BUILD,'text_aud.pkl'),'rb'))}
def jpw(a,g): return max(width(l,g) for l in a[7].split('\n'))
def check(i,t,wem=None):
    a=A[i]; g=GAME[a[1]]; em=g['em']
    top=(wem*em) if wem else (a[10] or max(jpw(a,g),a[11]*0.96))
    cap=a[9] or 1
    w=wrap(t,g,top); n=w.count('\n')+1
    return n<=cap, n, cap, round(top/em,1), round(max(width(l,g) for l in t.split('\n'))/em,1), w
if __name__=='__main__':
    E=json.load(open(sys.argv[1],encoding='utf-8'))
    bad=0
    for i,t in E.items():
        ok,n,cap,top,wid,w=check(i,t)
        if not ok or '-v' in sys.argv: print(('OK ' if ok else 'BAD'),i,f'lines {n}/{cap} top {top} raw {wid}',repr(w)); bad+=not ok
    print('checked',len(E),'bad',bad)
