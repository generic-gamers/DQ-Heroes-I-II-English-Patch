#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition: copy every sound bank out of the PS4 LINKDATA files (run where the game files are; Python 3.8+,
standard library only).

The PS4 builds keep their battle voices, event voices and sound effects in Koei Tecmo wave banks (_HBW/WBD, also
KTSR and RIFF/ATRAC9 sets) spread over LINKDATA.BIN and LINKDATA1-5.BIN, in a Japanese and a Western (English)
copy. The Switch build has the Japanese copies only. This writes each LINKDATA entry that holds sound data to its own
small file, so the Dub build can find the English copies without moving the whole LINKDATA files (about 15 GB).

  python dub_extract_banks.py PS4_DQH1_FOLDER PS4_DQH2_FOLDER OUTPUT_FOLDER
"""
import os, sys, struct, zlib, json
MAGIC=(b'_HBW',b'KTSR',b'RIFF',b'K4HD',b'KTSS')
def idx(p):
    b=open(p,'rb').read(); return [struct.unpack_from('<QQQQ',b,i) for i in range(0,len(b),32)]
def entry(f,e):
    off,size,cs,comp=e; f.seek(off); d=f.read(cs if comp else size)
    if not comp: return d
    c,n,tot=struct.unpack_from('<III',d,0); sz=struct.unpack_from(f'<{n}I',d,12); p=(12+4*n+127)&~127; out=bytearray()
    for s in sz:
        raw=min(c,tot-len(out))
        if s==raw: out+=d[p:p+s]
        else: l=struct.unpack_from('<I',d,p)[0]; out+=zlib.decompress(d[p+4:p+4+l])
        p=(p+s+127)&~127
    return bytes(out)
def kt(x):
    """KT-compressed block -> data (None if it is not one)"""
    try:
        c,n,tot=struct.unpack_from('<III',x,0)
        if not (0<n<100000 and 0<c<=1<<20 and tot>=len(x)//2 and 12+4*n<len(x)): return None
        sz=struct.unpack_from(f'<{n}I',x,12); p=(12+4*n+127)&~127; out=bytearray()
        for s in sz:
            raw=min(c,tot-len(out))
            if s==raw: out+=x[p:p+s]
            else: l=struct.unpack_from('<I',x,p)[0]; out+=zlib.decompress(x[p+4:p+4+l])
            p=(p+s+127)&~127
        return bytes(out) if len(out)==tot else None
    except Exception: return None
def nested(d, depth=0):
    """sound magics inside count-prefixed containers whose members are KT-compressed (two levels)"""
    hits={}
    if depth>=2 or len(d)<12: return hits
    n=struct.unpack_from('<I',d,0)[0]
    if not (0<n<50000 and 4+8*n<=len(d)): return hits
    T=[struct.unpack_from('<II',d,4+8*k) for k in range(n)]
    if not all(o+s<=len(d) for o,s in T): return hits
    for o,s in T:
        y=kt(d[o:o+s]) if s>16 else None
        if not y: continue
        for m in MAGIC:
            if m in y: hits[m.decode()]=hits.get(m.decode(),0)+y.count(m)
        for k,v in nested(y,depth+1).items(): hits[k]=hits.get(k,0)+v
    return hits
def main():
    if len(sys.argv)<4: print(__doc__); sys.exit(1)
    d1,d2,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
    ip=os.path.join(out,'index.json'); index=json.load(open(ip)) if os.path.exists(ip) else {}
    pp=os.path.join(out,'progress.json'); done=json.load(open(pp)) if os.path.exists(pp) else []
    log=open(os.path.join(out,'log.txt'),'a',encoding='utf-8')
    def say(*a):
        t=' '.join(str(x) for x in a); print(t,flush=True); log.write(t+'\n'); log.flush()
    for game,folder in (('dqh1',d1),('dqh2',d2)):
        for k in ['']+[str(i) for i in range(1,6)]:
            tag=f'{game}/LINKDATA{k}'
            if tag in done: say(tag,'already scanned'); continue
            bp=os.path.join(folder,f'LINKDATA{k}.BIN'); ip=os.path.join(folder,f'LINKDATA{k}.IDX')
            if not (os.path.exists(bp) and os.path.exists(ip)): continue
            E=idx(ip); say(f'{game} LINKDATA{k}: {len(E)} entries'); n0=len(index)
            try:
              with open(bp,'rb') as f:
                for i,e in enumerate(E):
                    if e[1]==0: continue
                    if game=='dqh2' and k=='' and i in (5373,5374): continue    # main voice banks, already in the build
                    if game=='dqh1' and k=='' and i in (6035,6036): continue
                    try: d=entry(f,e)
                    except Exception as ex: print('   entry',i,'unreadable:',ex); continue
                    hits={m.decode():d.count(m) for m in MAGIC if m in d}
                    if not hits:
                        hits={('nested_'+k):v for k,v in nested(d).items()}
                    if not hits: continue
                    name=f'{game}__LINKDATA{k}__{i:05d}.bin'
                    if name in index: continue
                    open(os.path.join(out,name),'wb').write(d)
                    index[name]={'game':game,'file':f'LINKDATA{k}','entry':i,'size':len(d),'magic':hits}
                    if i%100==0: print('   ',name,flush=True)
            except BaseException as ex:
                import traceback; say('   STOPPED in',tag,':',repr(ex)); log.write(traceback.format_exc()); log.flush()
                json.dump(index,open(os.path.join(out,'index.json'),'w'),indent=1); raise
            json.dump(index,open(os.path.join(out,'index.json'),'w'),indent=1)
            done.append(tag); json.dump(done,open(pp,'w'))
            say(f'   {len(index)-n0} new sound entries')
    say('Done:',len(index),'sound entries,',round(sum(v['size'] for v in index.values())/1e6),'MB. Output:',out)
if __name__=='__main__': main()
