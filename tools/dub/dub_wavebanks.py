# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition: English battle shouts and short voice lines in the Switch wave banks (KWBN, DSP).

The PS4 builds keep a Japanese and a Western copy of every voice wave bank (K4HD, ATRAC9); the Switch build has the
Japanese copy only. Each Switch bank was matched to its PS4 Japanese bank by content (the Switch streams equal the
PS4 Japanese streams: 8 kHz cross-correlation >= 0.9, the PS4 decode leads by the 256-sample ATRAC9 delay). The
game plays sounds by number: Switch sound i / variant j is PS4 program i / tone j (checked: 193 of 195 streams of
five banks agree). The PS4 Western twin bank (DQH2: entry + 379, DQH1: + 350) holds the English take of program i,
whose recordings may differ in number from the Japanese ones (variant j uses English tone j, or j mod n). Sounds
the English bank does not have, and English waves identical to the Japanese ones (sound effects), are left alone.

  python dub_wavebanks.py GAME MAP.json PS4_BANK_FOLDER     (writes DQH_DUB_WORK/wavebanks/GAME_eNNNN.bin + report)
MAP.json: {"switch_entry": ps4_jp_entry}; PS4_BANK_FOLDER: dub_extract_banks.py output."""
import os, sys, json, glob, subprocess, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import DUB_WORK
import wavebank as W
VGM=os.environ.get('DQH_VGMSTREAM','vgmstream-cli')
DSPENC=os.environ.get('DQH_DSPENC',os.path.join(os.path.dirname(os.path.abspath(__file__)),'dspenc'))
TWIN={'dqh2':379,'dqh1':350}
def decode_bank(entry, tmp):
    h,b,_=W.split(entry); n=len(W.streams(h))
    for f in glob.glob(os.path.join(tmp,'*')): os.remove(f)
    open(os.path.join(tmp,'b.wbh'),'wb').write(h); open(os.path.join(tmp,'b.wbd'),'wb').write(b)
    subprocess.run([VGM,'-S','0','-o',os.path.join(tmp,'s_?s.wav'),os.path.join(tmp,'b.wbd')],capture_output=True)
    out=[]
    for k in range(1,n+1):
        r=subprocess.run(['ffmpeg','-v','error','-i',os.path.join(tmp,f's_{k}.wav'),'-ac','1','-ar','48000','-f','s16le','pipe:1'],capture_output=True)
        out.append(np.frombuffer(r.stdout,'<i2').copy())
    return out
def encode(pcm):
    raw=subprocess.run([DSPENC],input=pcm.astype('<i2').tobytes(),capture_output=True,check=True).stdout
    return raw[:32], raw[32:]
def main(game, mapfile, ps4dir, switch_reader):
    M=json.load(open(mapfile)); out=os.path.join(DUB_WORK,'wavebanks'); os.makedirs(out,exist_ok=True)
    tmp=os.path.join(out,'_tmp'); os.makedirs(tmp,exist_ok=True); rep={}
    load=lambda e: open(os.path.join(ps4dir,f'{game}__LINKDATA__{e:05d}.bin'),'rb').read()
    for sw,je in sorted(M.items(),key=lambda t:int(t[0])):
        sw=int(sw); te=je+TWIN[game]
        if not os.path.exists(os.path.join(ps4dir,f'{game}__LINKDATA__{te:05d}.bin')): continue
        jb,tb=load(je),load(te)
        if jb==tb: continue
        jp_prog=W.k4hd_programs(W.split(jb)[0]); en_prog=W.k4hd_programs(W.split(tb)[0])
        jp=decode_bank(jb,tmp); en=decode_bank(tb,tmp)
        entry=switch_reader(sw); S=W.streams(W.split(entry)[0]); new={}
        for k,s_ in enumerate(S):
            ew=en_prog.get(s_['sound']); jw=jp_prog.get(s_['sound'])
            if not ew: continue
            w=ew[s_['sub']%len(ew)]
            if w is None or w>=len(en): continue
            x=en[w]
            if jw and s_['sub']<len(jw) and jw[s_['sub']] is not None and jw[s_['sub']]<len(jp) and np.array_equal(jp[jw[s_['sub']]],x): continue
            x=x[256:]; nz=np.nonzero(np.abs(x)>4)[0]; x=x[:nz[-1]+1+64] if len(nz) else x[:14]
            new[k]=x
        if not new: continue
        nb=W.rebuild_kwbn(entry,new,encode)
        open(os.path.join(out,f'{game}_e{sw:05d}.bin'),'wb').write(nb)
        rep[sw]={'ps4_jp':je,'ps4_en':te,'replaced':len(new),'streams':len(S)}
        print(game,sw,'English streams',len(new),'of',len(S),flush=True)
    json.dump(rep,open(os.path.join(out,f'{game}_report.json'),'w'),indent=1)
    print(game,'banks rebuilt:',len(rep),'streams replaced:',sum(v['replaced'] for v in rep.values()))
if __name__=='__main__':
    # Switch banks: SWITCH_BANKS folder with eNNNNN.bin entries (4th argument), or read through the NSP reader
    if len(sys.argv)>4:
        rd=lambda e: open(os.path.join(sys.argv[4],f'e{e:05d}.bin'),'rb').read()
    else:
        sys.path.insert(0,'/root/tools'); sys.path.insert(0,'/home/claude/w/proj')
        import nsw_ld as N
        rd=N.LD('/'+sys.argv[1]+'/').entry
    main(sys.argv[1],sys.argv[2],sys.argv[3],rd)
