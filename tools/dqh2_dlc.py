"""v1.14: grant the DQ Heroes II first-print serial-code bundle without the add-on.

The game reads add-on content as aoc:/DLCDATA.bin (loader 0x792c00, called per add-on from 0x804e64).
A record of type 10 (handler 0x793230) adds kind-1 entries (costume IDs; the costume grant in 0x6e5f50
accepts IDs 0x20-0x31 and sets the costume bit in the DQH2 save) and one kind-2 "present" entry
{id < 999, bonus balls, metal keys} (consumer 0x737e9c adds the counts to the shared "delivered"
counters once per present id; claimed at the Quester's Rest).

Patch 1 (boot): at the common exit of 0x804e64 jump to a cave that constructs the DLC manager singleton
if needed (same guard/ctor/atexit sequence as 0x804f18) and feeds it a built-in type-10 DLCDATA blob:
costumes 32 and 33 (Dragon Quest II hero, Lazarel/Teresa), present 998 = 3 bonus balls + 1 metal key.
Patch 2 (costume notice): in 0x6e5f50, skip the grant/notice when the costume bit is already set, so the
"costume obtained" message is shown once, not at every boot.
"""
import struct
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
CAVE=0xdc2c00
HOOK=0x804f8c          # mov w0, w22 (common exit of the add-on loader)
RET=0x804f90
NOTE_HOOK=0x6e6048     # orr w9, w9, w10 (costume bit set)
NOTE_CONT=0x6e604c
NOTE_SKIP=0x6e6148
COSTUMES=(32,33); PRESENT_ID=998; BALLS=3; KEYS=1

def blob():
    vals=[10,1,len(COSTUMES),*COSTUMES,PRESENT_ID,BALLS,KEYS]
    n=len(vals); hdr=4+8*n
    out=struct.pack('<I',n)+b''.join(struct.pack('<II',hdr+4*i,4) for i in range(n))+b''.join(struct.pack('<I',v) for v in vals)
    return out

SRC='''
inject:
    sub  sp, sp, #0x60
    stp  x29, x30, [sp, #0x50]
    str  x22, [sp, #0x48]
    adrp x21, #0x1841000
    ldr  x21, [x21, #0x8f0]
    adrp x19, #0x1840000
    ldr  x19, [x19, #0x6b0]
    ldarb w8, [x21]
    tbnz w8, #0, ready
    mov  x0, x21
    bl   #0xdc1040
    cbz  w0, ready
    mov  x0, x19
    bl   #0x792614
    adrp x0, #0x1836000
    ldr  x0, [x0, #0x4f0]
    mov  x1, x19
    adrp x2, #0x183a000
    ldr  x2, [x2, #0x838]
    bl   #0x19c
    mov  x0, x21
    bl   #0xdc2390
ready:
    mov  x0, sp
    bl   #0x7b7530
    mov  x0, sp
    mov  w1, wzr
    adr  x2, data
    bl   #0x7b7624
    mov  x0, x19
    mov  x1, sp
    bl   #0x793230
    ldr  x22, [sp, #0x48]
    ldp  x29, x30, [sp, #0x50]
    add  sp, sp, #0x60
    mov  w0, w22
    b    #0x804f90
note:
    tst  w9, w10
    b.eq setbit
    b    #0x6e6148
setbit:
    orr  w9, w9, w10
    b    #0x6e604c
    .balign 8
data:
'''
def build(cave=CAVE):
    ks=Ks(KS_ARCH_ARM64,KS_MODE_LITTLE_ENDIAN)
    code,_=ks.asm(SRC,cave); code=bytes(code)
    pad=(-len(code))%8; code+=bytes(pad)
    full=code+blob()
    tst,_=ks.asm('tst w9, w10',0); note=cave+code.index(bytes(tst))
    hook,_=ks.asm(f'b {cave:#x}',HOOK); nh,_=ks.asm(f'b {note:#x}',NOTE_HOOK)
    return {cave:full, HOOK:bytes(hook), NOTE_HOOK:bytes(nh)}, note
if __name__=='__main__':
    p,note=build(); print({hex(k):len(v) for k,v in p.items()}, hex(note)); print(blob().hex())
