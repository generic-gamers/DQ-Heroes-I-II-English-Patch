# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition: build the English in-game voice banks (see voicebank.py).

  python dub_voice.py SWITCH_ROMFS PS4_DQH1_FOLDER PS4_DQH2_FOLDER     (writes DQH_DUB_WORK/dqh1_e6071_en.bin, dqh2_e186_en.bin)

SWITCH_ROMFS     extracted Switch RomFS (dqh1/LINKDATA.*, dqh2/LINKDATA.*)
PS4_DQH1_FOLDER  extracted CUSA02769 (LINKDATA.BIN/IDX)
PS4_DQH2_FOLDER  extracted CUSA06740 (LINKDATA.BIN/IDX)
Needs ffmpeg (ATRAC9 decoding) and the dspenc encoder (gcc -O2 -o dspenc dspenc.c grok.c -lm)."""
import os, sys, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import DUB_WORK
import voicebank as V
def idx(p): b=open(p,'rb').read(); return [struct.unpack_from('<QQQQ',b,i) for i in range(0,len(b),32)]
def entry(binp, e):
    off,size,cs,comp=e
    with open(binp,'rb') as f: f.seek(off); d=f.read(cs if comp else size)
    if not comp: return d
    c,n,tot=struct.unpack_from('<III',d,0); sz=struct.unpack_from(f'<{n}I',d,12); p=(12+4*n+127)&~127; out=bytearray()
    for s in sz:
        raw=min(c,tot-len(out))
        if s==raw: out+=d[p:p+s]
        else: l=struct.unpack_from('<I',d,p)[0]; out+=zlib.decompress(d[p+4:p+4+l])
        p=(p+s+127)&~127
    return bytes(out)
JOBS=[('dqh1',6071,6036,3265,'dqh1_e6071_en.bin'),('dqh2',186,5374,2545,'dqh2_e186_en.bin')]
def main(rom,p1,p2):
    os.makedirs(DUB_WORK,exist_ok=True)
    for g,swe,pe,count,fn in JOBS:
        sw=entry(os.path.join(rom,g,'LINKDATA.BIN'),idx(os.path.join(rom,g,'LINKDATA.IDX'))[swe])
        pd=p1 if g=='dqh1' else p2
        en=entry(os.path.join(pd,'LINKDATA.BIN'),idx(os.path.join(pd,'LINKDATA.IDX'))[pe])
        nb,done=V.build(sw,en,count,log=sys.stdout)
        open(os.path.join(DUB_WORK,fn),'wb').write(nb); print(g,'voice clips replaced:',done,'of',len(V.container(sw)))
if __name__=='__main__': main(*sys.argv[1:4])
