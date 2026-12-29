import sys,os,struct,pickle,hashlib
exec(open('/tmp/w/db/rebuild.py').read().split("if __name__=='__main__'")[0])
from kt import kt_compress
OUT,_,_,_=pickle.load(open('/tmp/w/db/out1.pkl','rb')); S=pickle.load(open('/tmp/w/db/shipped_text.pkl','rb'))
idx,blob,_=shipped('/dqh2/'); E=[list(x) for x in idx]; base=ORIG['/dqh2/']+len(blob); add=bytearray(); n=0
for e in sorted(OUT):
    if OUT[e]==S[e]: continue
    raw=OUT[e]; c=E[e][3]; z=kt_compress(raw) if c else raw
    if c: assert kt_dec(z)==raw
    while (base+len(add))%0x200: add+=b'\0'
    E[e]=[base+len(add),len(raw),len(z),c]; add+=z; n+=1
while (base+len(add))%0x200: add+=b'\0'
P='/mnt/attach/outputs/Freeze_Tests/test_19a_text'; os.makedirs(P,exist_ok=True)
new=b''.join(struct.pack('<QQQQ',*x) for x in E); old=open(D+'dqh2.idx','rb').read()
open(P+'/text_new.bin','wb').write(add); open(P+'/index_new.bin','wb').write(new); open(P+'/index_v1.22.bin','wb').write(old)
h=lambda b: hashlib.sha256(b).hexdigest()
print('entries',n,'bytes',len(add),'base',base)
open(P+'/text_test.py','w',newline='\n').write(f'''# DQ Heroes II text test for the v1.22 patch (Undub or Dub). Adds the test text to an installed mod, or removes it again.
# Only romfs/dqh2/LINKDATA.BIN (text added at the end) and LINKDATA.IDX are changed. Undo restores both exactly.
import sys,os,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); ADD={len(add)}
BASES={{{base}:"{h(old)}"}}
NEW="{h(new)}"; BLOB="{h(bytes(add))}"
rd=lambda n: open(os.path.join(HERE,n),'rb').read(); h=lambda b: hashlib.sha256(b).hexdigest()
def find(p):
    p=p.strip().strip('"')
    for q in ('','romfs/dqh2','dqh2'):
        d=os.path.join(p,*q.split('/')) if q else p
        if os.path.exists(os.path.join(d,'LINKDATA.BIN')) and os.path.basename(os.path.abspath(d)).lower()=='dqh2': return d
def main():
    a=[x for x in sys.argv[1:] if x!='--undo']; undo='--undo' in sys.argv
    p=a[0] if a else input('Drag the mod folder (the one that contains romfs) here and press Enter: ')
    d=find(p)
    if not d: print('No romfs/dqh2 folder with LINKDATA.BIN found in',p); return 1
    B=os.path.join(d,'LINKDATA.BIN'); I=os.path.join(d,'LINKDATA.IDX'); size=os.path.getsize(B); cur=h(open(I,'rb').read())
    base=next(iter(BASES)); old=rd('index_v1.22.bin'); new=rd('index_new.bin'); blob=rd('text_new.bin')
    if h(old)!=BASES[base] or h(new)!=NEW or h(blob)!=BLOB: print('The test files are damaged; please copy the folder again.'); return 1
    if undo:
        if cur==BASES[base] and size==base: print('The test text is not installed. Nothing to do.'); return 0
        if size!=base+ADD or cur not in (NEW,BASES[base]): print('This is not a v1.22 mod with the test text. Nothing was changed.'); return 1
        open(I,'wb').write(old)
        with open(B,'r+b') as f: f.truncate(base)
        print('Test text removed. The mod is back to v1.22.'); return 0
    if cur==NEW and size==base+ADD: print('The test text is already installed.'); return 0
    if cur!=BASES[base] or size not in (base,base+ADD): print('This is not an unchanged v1.22 Undub mod (file size',size,'). Nothing was changed.'); return 1
    with open(B,'r+b') as f:
        f.seek(base); f.write(blob); f.truncate(base+ADD); f.flush(); os.fsync(f.fileno()); 
        
    with open(B,'rb') as f:
        f.seek(base); ok=h(f.read())==BLOB
    if not ok: print('Writing failed. Nothing else was changed.'); return 1
    open(I,'wb').write(new); print('Test text installed. Use undo_text_test.bat to remove it.'); return 0
if __name__=='__main__': sys.exit(main())
''')
for n_,a_ in (('install_text_test.bat',''),('undo_text_test.bat',' --undo')):
    open(P+'/'+n_,'w',newline='\r\n').write('@echo off\nrem Drag the mod folder (the one that contains romfs) onto this file.\nwhere py >nul 2>nul\nif %errorlevel%==0 (py -3 "%~dp0text_test.py" %*'+a_+') else (python "%~dp0text_test.py" %*'+a_+')\npause\n')
