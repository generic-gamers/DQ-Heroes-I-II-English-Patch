import sys,os,hashlib,subprocess,shutil,json,glob,struct
sys.path[:0]=['/tmp/m']; import jpx
W='/tmp/w/real'; S=W+'/romfs'; U=jpx.B
h=lambda p:(lambda x:[x.update(b) for b in iter(lambda f=open(p,'rb'):f.read(1<<24),b'')] and x.hexdigest())(hashlib.sha256())
m=json.load(open('/mnt/attach/outputs/Patch_v1.25/DQH_English_v1.25_Undub/data/manifest.json'))
if not os.path.exists(S+'/ok'):
    for g in('dqh1','dqh2'):
        os.makedirs(f'{S}/{g}',exist_ok=True); n=m[g]['orig_bin_size']; o=open(f'{S}/{g}/LINKDATA.BIN','wb'); v=1; skip=32
        while n:
            f=open(U+f'{g}/LINKDATA.7z.{v:03d}','rb'); f.seek(skip); skip=0
            while n:
                b=f.read(min(n,1<<24))
                if not b: break
                o.write(b); n-=len(b)
            v+=1
        o.close(); shutil.copyfile(U+g+'/LINKDATA.IDX',f'{S}/{g}/LINKDATA.IDX')
    for x in('BIN','IDX'): shutil.copyfile(U+'LINKDATA.'+x,S+'/LINKDATA.'+x)
    for V in('Undub','Dub'):
        for rel,f in json.load(open(f'/mnt/attach/outputs/Patch_v1.25/DQH_English_v1.25_{V}/data/manifest.json'))['files'].items():
            p=S+'/'+rel; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').truncate(f['orig_size'])
    open(S+'/ok','w').write('1')
V,emu=sys.argv[1],sys.argv[2]=='emu'; d=f'/mnt/attach/outputs/Patch_v1.25/DQH_English_v1.25_{V}'; m=json.load(open(d+'/data/manifest.json')); O=f'{W}/out'; shutil.rmtree(O,ignore_errors=True)
r=subprocess.run([sys.executable,'-B',d+'/apply_patch.py',S,O]+(['--emulator'] if emu else [])+(['--no-dub-movies'] if V=='Dub' else []),capture_output=True,text=True); print(V,sys.argv[2],'exit',r.returncode,r.stdout[-300:],r.stderr[-400:])
b=O+('/mods/contents/0100cd3000bdc000/DQHeroes_EN/romfs' if emu else '/atmosphere/contents/0100CD3000BDC000/romfs')
import ld
for nm in('root','dqh1','dqh2'):
    q=b+'/'+('' if nm=='root' else nm+'/')+'LINKDATA'; assert h(q+'.IDX')==m[nm]['new_idx_sha256']; I=ld.idx(q+'.IDX'); f=open(q+'.BIN','rb'); size=os.path.getsize(q+'.BIN'); assert size==m[nm]['new_bin_size']<1<<32
    f.seek(m[nm]['orig_bin_size']); assert hashlib.sha256(f.read()).hexdigest()==m[nm]['add_sha256']
    n=0
    for e in I:
        assert e[0]+(e[2] if e[3] else e[1])<=size
        if e[1] and e[3]: d_=ld.entry(None,e,f); assert len(d_)==e[1]; n+=1
    oq=S+'/'+('' if nm=='root' else nm+'/')+'LINKDATA.BIN'; a=open(oq,'rb'); f.seek(0)
    k=0
    while True:
        x=a.read(1<<24)
        if not x: break
        assert f.read(len(x))==x; k+=len(x)
    print('  ',nm,'index, size, appended data right; original part identical',k,'bytes; compressed entries unpacked',n)
for rel,f in m['files'].items(): assert h(b+'/'+rel)==f['sha256']
i=glob.glob(O+'/**/*.ips',recursive=True); assert len(i)==1 and h(i[0]).startswith('105fc042'); print('   movies',len(m['files']),'and program right',i[0][len(O):])
if V=='Dub':
    for rel,f in m['dub_movies'].items():
        x=hashlib.sha256(); [x.update(open(p,'rb').read()) for p in sorted(glob.glob(d+'/data/dub/'+rel+'.dqha.*'))]; assert x.hexdigest()==f['dqha_sha256']
    print('   Dub movie audio files complete',len(m['dub_movies']))
