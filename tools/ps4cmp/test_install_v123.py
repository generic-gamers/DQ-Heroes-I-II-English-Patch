import os,sys,struct,pickle,json,hashlib,subprocess,shutil,glob
P='/mnt/user-data/outputs/Patch_v1.23/DQH_English_v1.23_'; R='/tmp/w/i23'; v,emu=sys.argv[1],sys.argv[2]=='emu'
C=pickle.load(open('/tmp/w/trial_new/cache/entries.pkl','rb')); W=f'{R}_{v}'; shutil.rmtree(W,ignore_errors=True)
d=P+v; m=json.load(open(d+'/data/manifest.json')); h=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
root=None
for nm in('dqh1','dqh2','root'):
    q=W+'/romfs/'+('' if nm=='root' else nm); os.makedirs(q,exist_ok=True)
    if nm=='root':
        # rebuild the original launcher index: patched entries get their original values from the user's file if present
        cand=[p for p in glob.glob('/mnt/user-data/uploads/**/romfs/LINKDATA.IDX',recursive=True) if h(p)==m['root']['orig_idx_sha256']]
        if cand: shutil.copyfile(cand[0],q+'/LINKDATA.IDX')
        else: open(q+'/LINKDATA.IDX','wb').write(b'x'); root=h(q+'/LINKDATA.IDX')
    else: open(q+'/LINKDATA.IDX','wb').write(b''.join(struct.pack('<QQQQ',*e) for e in C[f'/{nm}/']['idx']))
    open(q+'/LINKDATA.BIN','wb').truncate(m[nm]['orig_bin_size'])
for rel,f in m['files'].items():
    p=W+'/romfs/'+rel; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').truncate(f['orig_size'])
t=W+'/patch'; os.makedirs(t)
for x in os.listdir(d): os.symlink(d+'/'+x,t+'/'+x) if x not in('data','apply_patch.py') else None
shutil.copyfile(d+'/apply_patch.py',t+'/apply_patch.py'); os.makedirs(t+'/data')
for x in os.listdir(d+'/data'):
    if x!='manifest.json': os.symlink(d+'/data/'+x,t+'/data/'+x)
if root: m['root']['orig_idx_sha256']=root; print('note: stand-in launcher index (original not at hand)')
json.dump(m,open(t+'/data/manifest.json','w'))
r=subprocess.run([sys.executable,t+'/apply_patch.py',W+'/romfs',W+'/out']+(['--emulator'] if emu else [])+(['--no-dub-movies'] if v=='Dub' else []),capture_output=True,text=True); print(v,'emulator' if emu else 'Switch','exit',r.returncode,(r.stdout.split('Writing')[-1] if r.returncode else r.stdout.strip().split('\n')[-1])[-300:],r.stderr[-300:])
b=W+('/out/mods/contents/0100cd3000bdc000/DQHeroes_EN/romfs' if emu else '/out/atmosphere/contents/0100CD3000BDC000/romfs')
for nm in('dqh1','dqh2','root'):
    s='' if nm=='root' else nm+'/'; assert h(f'{b}/{s}LINKDATA.IDX')==m[nm]['new_idx_sha256']
    with open(f'{b}/{s}LINKDATA.BIN','rb') as f: f.seek(m[nm]['orig_bin_size']); assert hashlib.sha256(f.read()).hexdigest()==m[nm]['add_sha256']
for rel,f in m['files'].items(): assert h(b+'/'+rel)==f['sha256']
ips=glob.glob(W+'/out/**/*.ips',recursive=True); assert len(ips)==1 and h(ips[0]).startswith('c2df5045'); print('   index, archives, movies and program right:',ips[0][len(W):])
if v=='Dub':
    n=0
    for rel,f in m['dub_movies'].items():
        x=hashlib.sha256()
        for p in sorted(glob.glob(d+'/data/dub/'+rel+'.dqha.*')): x.update(open(p,'rb').read())
        assert x.hexdigest()==f['dqha_sha256']; n+=1
    print('   Dub movie audio files complete:',n)
shutil.rmtree(W)
