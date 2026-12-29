import sys,struct,glob,os
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/lib'); import ld,g1t
D='/mnt/attach/outputs/Patch_v1.24/DQH_English_v1.24_%s/data/'
SZ={'dqh1':3261524480,'dqh2':3740846848}
class Rel:
    def __init__(s,ed,g):
        s.I=ld.idx(D%ed+g+'.idx'); s.P=sorted(glob.glob(D%ed+g+'.add*')); s.S=[os.path.getsize(p) for p in s.P]; s.g=g
    def rd(s,o,n):
        r=b''
        for p,z in zip(s.P,s.S):
            if o<z and n: f=open(p,'rb'); f.seek(o); b=f.read(min(n,z-o)); r+=b; n-=len(b); o=0
            else: o-=z if o>=z else 0
        return r
    def ent(s,e):
        o,z,c,k=s.I[e]; b=o-SZ[s.g]
        if b<0: return None
        if z==0: return b''
        r=s.rd(b,c if k else z); return ld.kt_decompress(r) if k else r
