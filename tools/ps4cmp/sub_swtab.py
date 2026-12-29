import sys; sys.path.insert(0,'/tmp/w')
from subload import *
def sw(g):
    if g=='I':
        c=ld.container(entry(NS+'dqh1/',58)); k=[i for i,z in enumerate(c) if len(z)==21000 or len(z)==12*1749]
        return k,rec(c[k[0]]),c
    d=entry(NS+'dqh2/',122); return 0,rec(ld.container(d)[0]),d
