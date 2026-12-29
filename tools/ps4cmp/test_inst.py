import os,json,hashlib,subprocess,shutil,sys
P='/mnt/attach/outputs/Freeze_Tests/test_23a'; I=json.load(open(P+'/files/info.json')); R='/tmp/w/t23/mod'; IPS='5C598E5025BF97BCEC69E67213B48503.ips'
def mk(ed,ips=b'OLDIPS',tail=b'TAIL'):
    shutil.rmtree(R,ignore_errors=True); os.makedirs(R+'/exefs')
    if ips is not None: open(R+'/exefs/'+IPS,'wb').write(ips)
    for g in('dqh1','dqh2'):
        i=I[g+'_'+(ed if isinstance(ed,str) else ed[g])]; d=f'{R}/romfs/{g}'; os.makedirs(d); shutil.copy(f"{P}/files/{g}_{i['edition']}.idx_old",d+'/LINKDATA.IDX')
        with open(d+'/LINKDATA.BIN','wb') as f: f.truncate(i['base']); f.seek(i['base']-4); f.write(tail)
def state():
    o=[]
    for r,_,fs in sorted(os.walk(R)):
        for n in sorted(fs):
            p=r+'/'+n; s=os.path.getsize(p)
            with open(p,'rb') as f: f.seek(max(0,s-3000000)); o.append((p[len(R):],s,hashlib.sha256(f.read()).hexdigest()))
    return o
def run(*a,path=R): r=subprocess.run([sys.executable,P+'/test_23a.py',path,*a],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).strip().split('\n')[-1]
for ed in('Undub','Dub'):
    for ips in(b'OLDIPS',None):
        mk(ed,ips); a=state(); print(ed,ips,run()); b=state(); assert a!=b
        for g in('dqh1','dqh2'):
            import struct; i=I[f'{g}_{ed}']; x=open(f'{R}/romfs/{g}/LINKDATA.IDX','rb').read(); assert max(o+c for o,s,c,z in struct.iter_unpack('<QQQQ',x))<=i['base']+i['add']==os.path.getsize(f'{R}/romfs/{g}/LINKDATA.BIN')
        assert open(R+'/exefs/'+IPS,'rb').read()==open(P+'/exefs/'+IPS,'rb').read()
        print('  again',run()); assert state()==b; print('  undo from romfs path',run('--undo',path=R+'/romfs')); assert state()==a,'not restored'; print('  undo again',run('--undo')); assert state()==a
# interrupted: text of game 1 written, nothing else
mk('Undub'); a=state(); f=open(R+'/romfs/dqh1/LINKDATA.BIN','r+b'); f.seek(0,2); f.write(b'x'*1000); f.close(); print('after interruption',run()); print(run('--undo')); assert state()==a
mk('Undub'); f=open(R+'/romfs/dqh2/LINKDATA.IDX','r+b'); f.write(b'zz'); f.close(); a=state(); print('other version',run()); assert state()==a
mk({'dqh1':'Undub','dqh2':'Dub'}); a=state(); print('mixed',run()); assert state()==a
print('wrong folder',run(path='/tmp')); shutil.rmtree(R)
