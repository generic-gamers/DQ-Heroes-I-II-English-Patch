# DQH2: accented letters through the real builder / measurer / draw list / name table
import sys,struct,emu,build17
from emu import *
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools')
from textbuild import to_game,width,GAME
from fontpatch import EXT
e=Emu(build17.final()); mu=e.mu; g=GAME['/dqh2/']; OUT=0x31094000
def cell(u):
    r=round(u[1]*2048); c=u[0]*4096
    if r==2012: return chr(32+round(c/24))
    if r==33*36: return EXT.get(0xa0+round(c/36),'?')
    return '[%d,%d]'%(round(c/36),round(r/36))
bad=0
for t in('Alcobaça','naïve Groß Rá','‘Übel’ “café” ÆæŒœ','plain ~^|{}@$=_`',''.join(EXT.values()),'★ × ア'):
    for size in(36.,30.):
        e.setup(size,cap1=0); e.quads(OBJ,120); n=e.call(0x8af9dc,[STATE,OBJ,e.text(t),120,0])&0xffffffff; end=e.rf(STATE+0x27e44)-100
        d=e.draw(OBJ,120); s=''.join(cell(q[1]) for q in d); q={round(r[0][2]-r[0][0],1) for r in d}
        e.setup(size,cap1=0); mu.mem_write(OUT,struct.pack('<4f',size,size,0,0)); m=e.call(0x8b5e4c,[STATE,STR,OUT,OUT+8,0],f1=1920.); w,=struct.unpack('<f',mu.mem_read(OUT+8,4)); ew=width(t,g)*size/36
        ok=s in(t,t.replace(' ','')) or s[::2] in(t,t.replace(' ','')) or '★' in t; b=not ok or abs(w-ew)>.3 or abs(end-ew)>.3; bad+=b
        print('BAD' if b else 'ok ',repr(t),'' if ok and '★' not in t else repr(s),'width',round(end,1),round(w,1),round(ew,1),'n',n,m&0xffffffff,q)
print('bad',bad)
