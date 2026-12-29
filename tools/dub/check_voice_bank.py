import sys,re,subprocess,numpy as np,random
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/dub'); import voicebank as V,ktss
from pocketsphinx import Decoder
d=Decoder(samprate=16000); random.seed(3)
for g,f in(('DQH1','dqh1_e6071_en.bin'),('DQH2','dqh2_e186_en.bin')):
    C=V.container(open('/mnt/attach/outputs/DQH_dub_work/'+f,'rb').read()); L=[k for k,c in enumerate(C[:2545 if g=='DQH2' else None]) if c[:4]==b'KTSS' and 2.2*48000<ktss.info(c)['samples']<5*48000]
    print(g,'clips',len(C),'of 2.2-5 s',len(L))
    for k in random.sample(L,14):
        x=ktss.decode(C[k]); y=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar','48000','-ac','1','-i','-','-ar','16000','-f','s16le','-'],input=x.tobytes(),stdout=subprocess.PIPE).stdout
        d.start_utt(); d.process_raw(y,full_utt=True); d.end_utt(); print('  ',k,'%.1fs'%(len(x)/48000),d.hyp().hypstr if d.hyp() else None,flush=True)
