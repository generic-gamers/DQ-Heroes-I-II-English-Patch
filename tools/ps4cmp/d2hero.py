# DQH2 hero select descriptions (Switch 0xad6880, PS4 0xb3a598): the game wraps them at 468 x scale (scale 1 or 0.85, kept in d9), 3 lines, line spacing 6.
import sys,pickle,struct
sys.path.insert(0,'/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools/ps4cmp')
from d2five import *
from unicorn.arm64_const import UC_ARM64_REG_D9
import os
A=[r for r in pickle.load(open(os.path.join(os.environ['DQH_WORK'],'build','text_aud.pkl'),'rb')) if r[0] in ('TT-19755','TT-19756')]
e=Emu(build17.final()); bad=0
for s in (1.0,0.85):
    for r in A:
        e.mu.reg_write(UC_ARM64_REG_D9,struct.unpack('<Q',struct.pack('<d',s))[0])
        # d9 holds a single in its low 32 bits on AArch64 (fmov s1,s9 reads them)
        e.mu.reg_write(UC_ARM64_REG_D9,struct.unpack('<I',struct.pack('<f',s))[0])
        n,right,h=run(e,0xad6884,30.*s,6.,0.,r[8])
        W=468*s; ok=n<=3 and right<=W+1 and n>=2; bad+=not ok
        print(r[0],'scale',s,'lines',n,'width',round(right,1),'of',round(W,1),'ok' if ok else 'WRONG')
    # without the d9 value the site must not wrap wider than the screen: d9 = 0 gives width 0 = no wrap
print('wrong',bad)
