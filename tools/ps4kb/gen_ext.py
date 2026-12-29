# writes ext_tab.h: letters of the extra font row
import sys,os; sys.dont_write_bytecode=True
sys.path.insert(0,os.environ.get('DQH_TOOLS','/mnt/attach/outputs/DQHeroes-I-II-English-Patch/tools'))
from fontpatch import EXT,EXTROW,adv_cell,PS4W   # PS4W: the PS4 width of each letter (28 Dec 2026)
xc=[]; xw=[]
for k in range(64):
    c=EXT.get(0xa0+k); xc.append(int.from_bytes(c.encode(),'big')&0xffff if c else 0); xw.append(int(PS4W[c] if c in PS4W else adv_cell(EXTROW[k])) if c else 0)
assert len(set(x for x in xc if x))==len([x for x in xc if x])
open('ext_tab.h','w').write('// made by gen_ext.py: letters of the extra font row (tools/fontpatch.py EXT): UTF-8 code (low 16 bits), advance in PS4 pixels (32 px letters)\nRC static const u16 XC[64]={'+','.join(hex(x) for x in xc)+'};\nRC const u8 XW[64]={'+','.join(map(str,xw))+'};\n')
