import sys,struct,pickle,os
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib'); import ld,g1t
B='/mnt/user-data/uploads/DQ Heroes I+II/DQ Heroes I+II (NSW) (Japan)/0100CD3000BDC000/romfs/'; V=157286400
IDX={g:ld.idx(B+g+'/LINKDATA.IDX') for g in('dqh1','dqh2')}
def rd(g,o,n):
    o+=32; r=b''
    while n:
        v,p=divmod(o,V); f=open(B+f'{g}/LINKDATA.7z.{v+1:03d}','rb'); f.seek(p); b=f.read(min(n,V-p)); assert b; r+=b; o+=len(b); n-=len(b)
    return r
def ent(g,e):
    o,s,c,z=IDX[g][e]; r=rd(g,o,c if z else s); return ld.kt_decompress(r) if z else r
