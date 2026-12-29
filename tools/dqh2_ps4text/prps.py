import bisect,sys,re
from feat import pi,pidx
from ps4sites import ripval
K=[x[0] for x in pi]
def pr(a,b):
    for k in range(bisect.bisect_left(K,a),len(pi)):
        if pi[k][0]>=b: break
        v=ripval(k); print(hex(pi[k][0]),pi[k][1],pi[k][2],'' if v is None else f'  ;={v}')
if __name__=='__main__':
    for r in sys.argv[1:]:
        a,b=[int(x,16) for x in r.split('-')]; print('=====',r); pr(a,b)
