import pickle
exec(open('/tmp/w/db/rebuild.py').read().split("if __name__=='__main__'")[0])
P='/mnt/attach/outputs/Freeze_Tests/test_19a_text/'; add=open(P+'text_new.bin','rb').read(); base=3867298816
E=list(struct.iter_unpack('<QQQQ',open(P+'index_new.bin','rb').read())); O=list(struct.iter_unpack('<QQQQ',open(P+'index_v1.22.bin','rb').read())); OUT=pickle.load(open('out1.pkl','rb'))[0]; ok=0
for e,(x,y) in enumerate(zip(E,O)):
    if x==y: continue
    o,r,z,c=x; d=add[o-base:o-base+z]; d=kt_dec(d) if c else d; assert d==OUT[e] and len(d)==r and c==y[3]; ok+=1; tabs(d)
print('changed entries',ok,'all read back correctly; zero-size entries at end in v1.22:',sum(1 for y in O if y[0]>=base))
