# test_27a installer on stand-in mods: over v1.22, over test_26a and test_23a (made with their own installers), again, undo, damaged, mixed, interrupted
import os,json,hashlib,subprocess,shutil,sys,struct
F='/mnt/attach/outputs/Freeze_Tests/'; R='/tmp/w/t27/mod'; IPS='5C598E5025BF97BCEC69E67213B48503.ips'; I=json.load(open(F+'test_27a/files/info.json'))
def mk(ed,ips=b'OLDIPS'):
    shutil.rmtree(R,ignore_errors=True); os.makedirs(R+'/exefs')
    if ips is not None: open(R+'/exefs/'+IPS,'wb').write(ips)
    for g in('dqh1','dqh2'):
        i=I[g+'_'+(ed if isinstance(ed,str) else ed[g])]; d=f'{R}/romfs/{g}'; os.makedirs(d); shutil.copy(f"{F}test_27a/files/{g}_{i['edition']}.idx_old",d+'/LINKDATA.IDX')
        with open(d+'/LINKDATA.BIN','wb') as f: f.truncate(i['base']); f.seek(i['base']-4); f.write(b'TAIL')
def state():
    o=[]
    for r,_,fs in sorted(os.walk(R)):
        for n in sorted(fs):
            p=r+'/'+n; s=os.path.getsize(p)
            with open(p,'rb') as f: f.seek(max(0,s-3000000)); o.append((p[len(R):],s,hashlib.sha256(f.read()).hexdigest()))
    return o
def run(t,*a,path=R): r=subprocess.run([sys.executable,f'{F}{t}/{t}.py',path,*a],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).strip().split('\n')[-1]
def good(ed):
    for g in('dqh1','dqh2'):
        n=f'{g}_{ed}'; i=I[n]; b=open(f'{R}/romfs/{g}/LINKDATA.BIN','rb'); b.seek(i['base']); assert b.read()==open(f'{F}test_27a/files/{n}.add','rb').read(),n+' text'
        x=open(f'{R}/romfs/{g}/LINKDATA.IDX','rb').read(); assert x==open(f'{F}test_27a/files/{n}.idx_new','rb').read(); assert max(o+c for o,s,c,z in struct.iter_unpack('<QQQQ',x))<=i['base']+i['add']==os.path.getsize(f'{R}/romfs/{g}/LINKDATA.BIN')
    assert open(R+'/exefs/'+IPS,'rb').read()==open(F+'test_27a/exefs/'+IPS,'rb').read(); return 'text, index and program right'
for ed in('Undub','Dub'):
    for ips in(b'OLDIPS',None):
        for chain in([],['test_26a'],['test_25a'],['test_24a'],['test_23a'],['test_23a','test_26a']):
            mk(ed,ips); a=state()
            for t in chain: r=run(t); assert r[0]==0,(t,r)
            r=run('test_27a'); assert r[0]==0,r; g=good(ed); b=state(); r2=run('test_27a'); assert state()==b and 'already' in r2[1],r2
            u=run('test_27a','--undo'); assert u[0]==0 and state()==a,(chain,u); print(ed,'no .ips' if ips is None else '',chain,g,'| again: unchanged | undo: exact')
# the user's folder: v1.22 text, then test_26a; only the program file replaced by hand
mk('Undub'); run('test_26a'); shutil.copy(F+'test_27a/exefs/'+IPS,R+'/exefs/'+IPS); print('26a text with 27a program',run('test_27a')); good('Undub')
mk('Undub'); a=state(); f=open(R+'/romfs/dqh1/LINKDATA.BIN','r+b'); f.seek(0,2); f.write(b'x'*1000); f.close(); print('after interruption',run('test_27a')); good('Undub'); run('test_27a','--undo'); assert state()==a
mk('Undub'); f=open(R+'/romfs/dqh2/LINKDATA.IDX','r+b'); f.write(b'zz'); f.close(); a=state(); print('other version',run('test_27a')); assert state()==a
mk({'dqh1':'Undub','dqh2':'Dub'}); a=state(); print('mixed',run('test_27a')); assert state()==a
shutil.rmtree('/tmp/w/t27')
