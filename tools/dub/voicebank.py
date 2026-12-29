# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition: English in-game voice banks.

The Switch voice bank is one LINKDATA entry holding a count-prefixed list of KTSS (DSP-ADPCM, mono, 48 kHz) clips:
  DQH1 entry 6071, 3,265 clips;  DQH2 entry 186, 2,691 clips.
The PS4 release has a Japanese and an English bank of ATRAC9 RIFF clips in the same order:
  DQH1 LINKDATA.BIN entries 6035 (Japanese) / 6036 (English), 3,265 clips;
  DQH2 LINKDATA.BIN entries 5373 (Japanese, 2,545) / 5374 (English, 2,547).
The Switch Japanese clips are the PS4 Japanese clips sample for sample (same lengths, correlation 0.9999 after the
ATRAC9 decoder delay of 256 samples and a sign flip), so clip k of the Switch bank is clip k of the PS4 banks.
DQH2 Switch clips 2545-2690 are Switch-only lines with no English recording; they stay Japanese.
Each English clip is decoded (ffmpeg's ATRAC9 decoder), trimmed by the RIFF 'fact' delay, sign-flipped like the
Switch clips and encoded to DSP-ADPCM (dspenc, from jackoalan's encoder), keeping the Switch KTSS header layout."""
import struct, subprocess, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ktss
def container(d):
    n=struct.unpack_from('<I',d,0)[0]; T=[struct.unpack_from('<II',d,4+8*k) for k in range(n)]
    return [d[o:o+s] for o,s in T]
def build_container(subs):
    n=len(subs); out=bytearray(struct.pack('<I',n)); pos=4+8*n; toc=[]
    for s in subs: toc.append((pos,len(s))); pos+=len(s)
    for o,s in toc: out+=struct.pack('<II',o,s)
    for s in subs: out+=s
    return bytes(out)
def fact(r):
    p=12
    while p<len(r)-8:
        cid=r[p:p+4]; sz=struct.unpack_from('<I',r,p+4)[0]
        if cid==b'fact': return struct.unpack_from('<III',r,p+8)
        p+=8+sz+(sz&1)
def at9_pcm(r):
    n,delay,_=fact(r)
    pcm=subprocess.run(['ffmpeg','-v','error','-f','wav','-i','pipe:0','-f','s16le','-ac','1','-ar','48000','pipe:1'],
                       input=r,capture_output=True,check=True).stdout
    x=np.frombuffer(pcm,'<i2')[delay:delay+n]
    return (-x.astype(np.int32)).clip(-32768,32767).astype(np.int16)
def build(switch_bank, ps4_en_bank, count, log=None):
    sw=container(switch_bank); en=container(ps4_en_bank); out=list(sw); done=0
    for k in range(count):
        if not en[k] or not sw[k]: continue
        out[k]=ktss.encode(at9_pcm(en[k]),48000,template=sw[k]); done+=1
        if log and k%200==0: print(f'  {k}/{count}',file=log,flush=True)
    return build_container(out), done
