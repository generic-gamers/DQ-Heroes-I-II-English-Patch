# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
"""v1.01: English name-entry keyboard for DQH1 and DQH2 (replaces the kana grids) and 1-byte name storage in DQH1."""
import struct
from textbuild import to_game
RO=(0xdc3000,0x17a0285)
FREE=[0x1013bc8,0x1013c6f]     # unreferenced Western-keyboard strings left in rodata (checked: no relocations, no code refs)
P1=["ABCDEFGHIJKLMNO","PQRSTUVWXYZ.,'-","abcdefghijklmno","pqrstuvwxyz!?&:","0123456789()/\";","‘’+*#<>["]
P2=["àâéèêñøüÜ      ","               ","               ","               ","               ","        "]
SIDE1=["àé","←","OK"]; SIDE2=["Aa","←","OK"]
def cells(rows):
    out={}
    for r,row in enumerate(rows):
        for c,ch in enumerate(row):
            b,col=divmod(c,5); out[b*30+r*5+col]=ch
    return out
def build(IMG,put,REL):
    """REL: slot address -> rela record offset. Returns notes."""
    free=[FREE[0]]
    cache={}
    def addr_of(s,enc):
        b=to_game(s,enc) if s not in ('←',) else s.encode(enc)
        key=(b,)
        if key in cache: return cache[key]
        i=IMG.find(b+b'\0',RO[0],RO[1])
        if i<0:
            a=free[0]; assert a+len(b)+1<=FREE[1],'free space'
            put(a,b+b'\0','kb string'); free[0]+=len(b)+1; i=a
        cache[key]=i; return i
    notes=[]
    for name,(t1,t2),enc in [('dqh1',(0x17b67c0,0x17b6b80),'cp932'),('dqh2',(0x180c7c8,0x180cb88),'utf-8')]:
        cache.clear()
        for base,rows,side in [(t1,P1,SIDE1),(t2,P2,SIDE2)]:
            cm=cells(rows)
            for k,lab in enumerate(side): cm[90+k]=lab
            for idx,ch in cm.items():
                slot=base+8*idx
                assert slot in REL,(name,hex(slot),idx,ch)
                a=addr_of(ch,enc)
                put(REL[slot]+16,struct.pack('<q',a),f'kb {name} cell')
        notes.append(name)
    return notes
