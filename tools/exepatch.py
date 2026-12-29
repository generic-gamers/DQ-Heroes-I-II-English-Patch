# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import struct, json, pickle, re, sys
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN
import codes
from textbuild import to_game, wrap, GAME, width
from fontpatch import REMAP
IMG=open(MAIN_NSO,'rb').read()
# m_ascii_dw tables (96 floats each) in the 1.0.3 executable, from its symbol table
SY={'_ZN8NActProj5CFont10m_ascii_dwE':(0x1013e78,384),'_ZN7NRaptor5CFont10m_ascii_dwE':(0x1002e28,384),'_ZN5CFont10m_ascii_dwE':(0x1043ed8,384)}
ks=Ks(KS_ARCH_ARM64,KS_MODE_LITTLE_ENDIAN)
P=[]          # (mem_offset, new_bytes, old_bytes, note)
def put(off,new,note):
    old=IMG[off:off+len(new)]
    if old!=new: P.append((off,new,old,note))
W=json.load(open(os.path.join(BUILD,'ascii_widths.json')))
# 1. ASCII advance tables
for sym,key in [('_ZN8NActProj5CFont10m_ascii_dwE','dqh1'),('_ZN7NRaptor5CFont10m_ascii_dwE','launcher'),('_ZN5CFont10m_ascii_dwE','dqh2')]:
    a,sz=SY[sym]; assert sz==384
    put(a,struct.pack('<96f',*W[key][:96]),'width table '+sym)
# 2. ASCII quad width
# v1.01: the DQH1 and DQH2 glyph builders now take the ASCII quad width straight from the font em size,
# so every caller gets full-width quads (v1.00 patched only the callers that use an fmov immediate).
# The launcher (NRaptor, code below 0x32000) still uses its own quad parameter, so those sites keep the 31/36 em patch.
for a,kind,rd,_ in json.load(open(os.path.join(TOOLS,'quad_sites_final.json'))):
    if a>=0x32000: continue
    val='31.0' if kind=='24' else '0.875'
    enc=bytes(ks.asm(f'fmov s{rd}, #{val}')[0])
    assert IMG[a:a+4]==bytes(ks.asm(f'fmov s{rd}, #{"0.5" if kind=="0.5" else "24.0"}')[0]),hex(a)
    put(a,enc,f'ascii quad width {kind}->{val}')
import re as _re
def _orr(x):
    # capstone prints "orr wN, wzr, #k" as "mov wN, #k"; both encodings exist in the image
    return _re.sub(r'^mov (w\d+), #(\w+)$',r'orr \1, wzr, #\2',x)
def code(a,old_asm,new_asm,note):
    o=b''.join(bytes(ks.asm(x,a+4*i)[0]) for i,x in enumerate(old_asm))
    if IMG[a:a+len(o)]!=o:
        old2=[_orr(x) for x in old_asm]
        o2=b''.join(bytes(ks.asm(x,a+4*i)[0]) for i,x in enumerate(old2))
        assert IMG[a:a+len(o2)]==o2,(hex(a),note,IMG[a:a+len(o)].hex(),o.hex())
        o=o2; new_asm=[_orr(x) for x in new_asm]
    n=b''.join(bytes(ks.asm(x,a+4*i)[0]) for i,x in enumerate(new_asm))
    assert len(n)==len(o)
    put(a,n,'code '+note)

# v1.08: DQH1 word wrap. The DQH1 text measurer (0x15dcb8) and glyph builder (0x158db4) already wrap at a width, but with the
# Japanese per-character rule (a line may break after any letter). For single-byte text a line now breaks only at a space,
# and only when the next word does not fit; long words and all Japanese text keep the old rule. Cave code is in the zero
# padding after the PLT (inside the text segment). See dqh1_wrap.py; tested on the real functions with unicorn (emu_tests/).
import dqh1_wrap as _w
assert IMG[_w.CAVE:_w.CAVE+0x800]==bytes(0x800),'wrap cave is not empty'
_blob,_m,_b=_w.build()
put(_w.CAVE,_blob,'code dqh1 word wrap cave')
for _hook,_old,_tgt in ((_w.M_HOOK,'ldr s16, [x19]',_m),(_w.B_HOOK,'ldr s15, [x23]',_b)):
    assert IMG[_hook:_hook+4]==bytes(ks.asm(_old,_hook)[0]),hex(_hook)
    put(_hook,bytes(ks.asm(f'b {_tgt:#x}',_hook)[0]),'code dqh1 word wrap hook')
# v1.10: DQH2 word wrap (see dqh2_wrap.py). In windows that use DQH2's wrap flag, a space now becomes a line break when the
# next word does not fit; tested on the real builder with unicorn (emu_tests/run_builder2.py, t_dqh2.py).
import dqh2_wrap as _w2
_b2,_c2=_w2.build()
assert IMG[_c2:_c2+len(_b2)+16]==bytes(len(_b2)+16),'dqh2 wrap cave is not empty'
assert IMG[_w2.HOOK:_w2.HOOK+4]==bytes(ks.asm('ldrb w9, [x22]',_w2.HOOK)[0]),'dqh2 wrap hook'
put(_c2,_b2,'code dqh2 word wrap cave')
put(_w2.HOOK,bytes(ks.asm(f'b {_c2:#x}',_w2.HOOK)[0]),'code dqh2 word wrap hook')
# v1.14: DQ Heroes II first-print serial-code bundle (DQ II hero costumes for Lazarel/Teresa, 3 bonus balls, 1 metal key)
# granted without the add-on: a built-in type-10 DLCDATA record is fed to the DLC manager at the end of the add-on
# loader, and the costume notice is shown only while the costume is still locked (see dqh2_dlc.py).
import dqh2_dlc as _dl
_dp,_dn=_dl.build()
assert IMG[_dl.CAVE:_dl.CAVE+len(_dp[_dl.CAVE])+16]==bytes(len(_dp[_dl.CAVE])+16),'dlc cave is not empty'
assert IMG[_dl.HOOK:_dl.HOOK+4]==bytes(ks.asm('mov w0, w22',_dl.HOOK)[0]),'dlc hook'
assert IMG[_dl.NOTE_HOOK:_dl.NOTE_HOOK+4]==bytes(ks.asm('orr w9, w9, w10',_dl.NOTE_HOOK)[0]),'dlc notice hook'
for _a,_b in _dp.items(): put(_a,_b,'code dqh2 first-print bundle')
# v1.21: DQH2 hero-select descriptions use the full PS4 text (the Switch array held 42 glyphs, the PS4 one 378): two new 96-quad
# arrays are appended to the hero-select object, initialised, drawn and registered for drawing (see dqh2_slots.py; unicorn test
# emu_tests/t_slots.py). Stage 1 of the slot expansion.
import dqh2_slots as _sl
_sp=_sl.build()
assert IMG[_sl.CAVE:_sl.CAVE+0x200]==bytes(0x200),'slots cave is not empty'
for _a,_b in _sp.items(): put(_a,_b,'code dqh2 hero-select slots')
# v1.09: DQH2 measurer (0x8b5e4c) returns a glyph count that skips line breaks, but the draw loop spends one step per
# character including breaks, so an n-break string lost its last n characters. The newline path now falls into the
# counter increment (0x8b681c) instead of skipping it.
assert IMG[0x8b6518:0x8b651c]==bytes(ks.asm('b 0x8b6820',0x8b6518)[0]),'dqh2 count hook'
put(0x8b6518,bytes(ks.asm('b 0x8b681c',0x8b6518)[0]),'code dqh2 count newlines')
# DQH1 NActProj::CFont glyph builder, both ASCII paths: quad width = [font+0x10] (em) instead of [font+0x18] (em/2)
for a,dst in [(0x159588,'x22'),(0x1596f0,'x22')]:
    code(a,['ldp s1, s2, [x19]','ldp s3, s4, [x19, #0x18]','fadd s2, s2, s4','fadd s1, s1, s3',f'str s2, [{dst}, #0x34]',f'str s1, [{dst}, #0x30]'],
           ['ldp s1, s2, [x19]','ldr s3, [x19, #0x10]','ldr s4, [x19, #0x1c]','fadd s2, s2, s4','fadd s1, s1, s3',f'stp s1, s2, [{dst}, #0x30]'],'dqh1 ascii quad = em')
# DQH2 CFont glyph builder, both ASCII paths: quad width = font height (em) instead of the 24/36 em parameter
code(0x8b0758,['ldr x10, [sp, #0x58]'],['ldur x10, [x29, #-0xa8]'],'dqh2 ascii quad = em')
code(0x8b09c0,['ldr x8, [sp, #0x58]'],['ldur x8, [x29, #-0xa8]'],'dqh2 ascii quad = em')
# 2b. English name-entry keyboard + DQH1 1-byte name storage (v1.01)
import kbpatch
_mod0=struct.unpack_from('<I',IMG,4)[0]; _dyn=_mod0+struct.unpack_from('<i',IMG,_mod0+4)[0]
_D={}; _p=_dyn
while True:
    _t,_v=struct.unpack_from('<qQ',IMG,_p); _p+=16
    if _t==0: break
    _D.setdefault(_t,_v)
REL={}
for _q in range(_D[7],_D[7]+_D[8],24):
    _off,_info,_add=struct.unpack_from('<QQq',IMG,_q)
    if (_info&0xffffffff)==1027: REL[_off]=_q      # R_AARCH64_RELATIVE
kbpatch.build(IMG,put,REL)
# DQH1 name editor (2-byte units -> 1-byte units)
code(0x2b6b04,['lsl x15, x15, #1'],['lsl x15, x15, #0'],'dqh1 name accept index')
code(0x2b6b28,['bfi w8, w14, #1, #0x1f'],['add w8, w14, #1'],'dqh1 name accept terminator')
code(0x2b6be0,['add x8, x0, x10, lsl #1'],['add x8, x0, x10'],'dqh1 name back cell')
code(0x2b6c00,['bfi w11, w10, #1, #0x1f'],['add w11, w10, #1'],'dqh1 name back cell')
code(0x2b6c1c,['lsl x9, x9, #1'],['lsl x9, x9, #0'],'dqh1 name back cell')
code(0x2b6108,['add x10, x19, x10, lsl #1'],['add x10, x19, x10'],'dqh1 name B button')
code(0x2b6124,['bfi w10, w9, #1, #0x1f'],['add w10, w9, #1'],'dqh1 name B button')
code(0x2b6138,['lsl x8, x8, #1'],['lsl x8, x8, #0'],'dqh1 name B button')
code(0x2ad158,['lsr x8, x0, #1'],['lsr x8, x0, #0'],'dqh1 name cursor init')
code(0x2b6864,['add x21, x21, #2'],['add x21, x21, #1'],'dqh1 name slot display')
code(0x2b6a14,['asr w9, w9, #1'],['asr w9, w9, #0'],'dqh1 keyboard cell quads')
# v1.05: player names of up to 7 letters (were 6) in both games.
# DQH1: the name field is drawn from an embedded array of 6 glyph quads (0x48 bytes each) at object+0x6888, directly followed by the
# 120 keyboard-cell quads. The keyboard grid only uses cells 0..92, so the last 7 quads of that array (cells 113..119, object+0x8a00)
# are free: the name array is moved there and given 7 slots.
code(0x2b5c84,['mov w8, #0x68ac'],['mov w8, #0x8a24'],'dqh1 name quads (ctor base)')
code(0x2b5ca8,['add x26, x19, x20'],['sub x26, x25, #0x24'],'dqh1 name quads (ctor)')
code(0x2b5cb0,['str x22, [x26, #0x6888]'],['str x22, [x26]'],'dqh1 name quads (ctor)')
code(0x2b5d48,['str x8, [x26, #0x68b8]'],['str x8, [x26, #0x30]'],'dqh1 name quads (ctor)')
code(0x2b5d50,['cmp x20, #0x1b0'],['cmp x20, #0x1f8'],'dqh1 name quads (ctor count 7)')
code(0x2ac480,['mov w11, #0x6888'],['mov w11, #0x8a00'],'dqh1 name quads (draw list)')
code(0x2ac4f4,['cmp x8, #0x1b0'],['cmp x8, #0x1f8'],'dqh1 name quads (draw list count 7)')
code(0x2b6768,['mov w14, #0x6888'],['mov w14, #0x8a00'],'dqh1 name quads (layout)')
code(0x2b6868,['cmp x26, #6'],['cmp x26, #7'],'dqh1 name slots 7')
code(0x2b681c,['cmp w8, #5'],['cmp w8, #6'],'dqh1 name full at 7')
code(0x2b6b34,['cmp w8, #5'],['cmp w8, #6'],'dqh1 name cursor limit 7')
# DQH2: the name text object (obj+0x1b78, capacity 6 glyph quads) is followed by the 20-quad heading array; the keyboard side-cell
# array just before it has 6 quads but only 3 cells (OK, back, Aa), so the name array moves down by one quad (0x1b30) and gets 7.
code(0xaa6d84,['mov w8, #0x1b9c'],['mov w8, #0x1b54'],'dqh2 name quads (ctor base)')
code(0xaa6dac,['str w20, [x27, #0x1b80]'],['str w20, [x27, #0x1b38]'],'dqh2 name quads (ctor)')
code(0xaa6db0,['str x24, [x27, #0x1b78]'],['str x24, [x27, #0x1b30]'],'dqh2 name quads (ctor)')
code(0xaa6dbc,['str x25, [x27, #0x1b98]'],['str x25, [x27, #0x1b50]'],'dqh2 name quads (ctor)')
code(0xaa6e40,['str wzr, [x27, #0x1ba4]'],['str wzr, [x27, #0x1b5c]'],'dqh2 name quads (ctor)')
code(0xaa6e48,['str x8, [x27, #0x1ba8]'],['str x8, [x27, #0x1b60]'],'dqh2 name quads (ctor)')
code(0xaa6e4c,['str wzr, [x27, #0x1bb0]'],['str wzr, [x27, #0x1b68]'],'dqh2 name quads (ctor)')
code(0xaa6e50,['cmp x22, #0x1b0'],['cmp x22, #0x1f8'],'dqh2 name quads (ctor count 7)')
code(0xaa7f0c,['mov w8, #0x1b78'],['mov w8, #0x1b30'],'dqh2 name quads (layout)')
code(0xaa8078,['mov w9, #0x1b78'],['mov w9, #0x1b30'],'dqh2 name quads (placeholders)')
code(0xaa7e34,['mov w3, #6'],['mov w3, #7'],'dqh2 name glyph capacity 7')
code(0xaa8080,['mov w8, #6'],['mov w8, #7'],'dqh2 name placeholder slots 7')
code(0xaa7f18,['cmp w19, #5'],['cmp w19, #6'],'dqh2 name placeholders needed')
code(0xaa7240,['cmp w0, #6'],['cmp w0, #7'],'dqh2 name length limit 7')
code(0xaa72e8,['cmp w8, #5'],['cmp w8, #6'],'dqh2 name cursor limit 7')
code(0xaa7408,['cmp w0, #5'],['cmp w0, #6'],'dqh2 name cursor clamp (delete)')
code(0xaa7410,['mov w0, #5'],['mov w0, #6'],'dqh2 name cursor clamp (delete)')
code(0xaa05c0,['cmp w0, #5'],['cmp w0, #6'],'dqh2 name cursor clamp (default name)')
code(0xaa05c8,['mov w0, #5'],['mov w0, #6'],'dqh2 name cursor clamp (default name)')
# 2b2. DQH1 title menu frame: right edge 452 -> 476. "Create Adventure Log" is 344 units at full size = 275 at the v1.05 font scale 0.8; 22 px padding each side -> 320 wide
code(0x1adb70,['mov w9, #0x1c4'],['mov w9, #0x1dc'],'dqh1 title menu width')
# the frame itself is drawn from floats (x 148, y 116, w 312, h 178): width 312 -> 336 (= 320 + 2 x 8 px border)
code(0x1adb54,['add w10, w9, #0x880, lsl #12'],['add w10, w9, #0x940, lsl #12'],'dqh1 title menu frame width')
# each menu row (highlight bar) is 296 wide (x2 - x1 of the old rect): 296 -> 320
code(0x1adb88,['mov w9, #0x43940000'],['mov w9, #0x43a00000'],'dqh1 title menu row width')
# v1.22 test (DQH_S8=1): DQH2 title menu (constructor 0x916eec): the two labels "Create Adventure Log" / "Delete Adventure Log" touch the
# right border. Per-row pair (+0x4,+0x8 of each 0x1d0-byte row at ctor+0xe58) = 48.0 x 48.0 is assumed to be the label size; rows 1 and 2
# get 40.0 (0x42200000); row 0 "Venture Forth" and everything else keep 48.0. Row 3's first store is dropped (the menu has 3 items).
if os.environ.get('DQH_S8','0')=='1':
    code(0x917030,['str w10, [x19, #0x102c]','str w10, [x19, #0x1030]','str w10, [x19, #0x11fc]','str w10, [x19, #0x1200]','str w10, [x19, #0x13cc]'],
         ['mov w11, #0x42200000','str w11, [x19, #0x102c]','str w11, [x19, #0x1030]','str w11, [x19, #0x11fc]','str w11, [x19, #0x1200]'],'dqh2 title menu label size rows 1-2')
# v1.22 test (DQH_S9=1): DQH2 boss/target gauge monster name (fn ~0x958780). The name is drawn by the immediate-mode text function 0x8c1080 into
# 12 quads taken from the per-frame quad pool, so names longer than 12 glyphs were cut ("knight abe"). The quad count is raised to 32
# (longest English monster name is 29 glyphs) at the four places that use it: pool allocation, capacity argument, draw-list end, byte total.
if os.environ.get('DQH_S9','0')=='1':
    code(0x9588b0,['add w9, w10, #0xc'],['add w9, w10, #0x20'],'dqh2 boss name quads: pool allocation 12->32')
    code(0x958b94,['mov w3, #0xc'],['mov w3, #0x20'],'dqh2 boss name quads: capacity 12->32')
    code(0x958ca0,['add x13, x20, #0x360'],['add x13, x20, #0x900'],'dqh2 boss name quads: draw range end')
    code(0x958cdc,['add w10, w12, #0x360'],['add w10, w12, #0x900'],'dqh2 boss name quads: draw-list bytes')
# v1.23 test (DQH_S8=1): DQH1 title menu (constructor 0x1adb24), same row layout as DQH2 but stride 0x1e0: the full PS4 labels "Create Adventure Log" /
# "Delete Adventure Log" are used again (the v1.07 shortening is gone), so rows 1 and 2 are drawn at 40.0 instead of 48.0 as in DQH2.
if os.environ.get('DQH_S8','0')=='1':
    code(0x1adc60,['str w10, [x19, #0x103c]','str w10, [x19, #0x1040]','str w10, [x19, #0x121c]','str w10, [x19, #0x1220]','str w10, [x19, #0x13fc]'],
         ['mov w11, #0x42200000','str w11, [x19, #0x103c]','str w11, [x19, #0x1040]','str w11, [x19, #0x121c]','str w11, [x19, #0x1220]'],'dqh1 title menu label size rows 1-2')
# v1.23 test (DQH_S10=1): DQH2 text measurer 0x8b5e4c counted glyphs but skipped line breaks, while the draw loop walks every byte, so a string with n
# breaks lost its last n characters (autosave notice: "slot." -> "slo"); v1.07 worked around it by padding every wrapped string with n spaces.
# The newline branch at 0x8b6518 now falls into the counter increment (0x8b681c) like any glyph, so no padding is needed (assemble_text.py drops it when DQH_S10=1).
if os.environ.get('DQH_S10','0')=='1':
    code(0x8b6518,['b #0x8b6820'],['b #0x8b681c'],'dqh2 measurer counts line breaks')
# 2c. launcher Yes/No (not in the translation table)
assert IMG[0x1002e0a:0x1002e10]=='はい'.encode() and IMG[0x1002e11:0x1002e1a]=='いいえ'.encode()
put(0x1002e0a,b'Yes\0\0\0','string launcher yes')
put(0x1002e11,b'No\0'+b'\0'*6,'string launcher no')
# 3. strings
H,ROWS=load_tt()
SHORT={"DRAGON QUEST HEROES: The World Tree's Woe and the Blight Below":"DRAGON QUEST HEROES"}
STR_LOG=[]
g=GAME['/dqh2/']; LAUNCHER_END=0x17a4000      # strings of the launcher lie below, then DQH1 (cp932), then DQH2 (UTF-8)
# v1.12: reviewed Opus retranslations of Switch-only strings (already in Switch notation)
import json as _json
_op=os.path.join(TRANSLATION,'opus_v112.json')
OPUS112=_json.load(open(_op,encoding='utf-8')) if os.path.exists(_op) else {}
for r in ROWS:
    if not str(r[4]).startswith('exefs') or r[2]=='Unused / Leftover' or not r[12]: continue
    j=(r[11] or '').replace('\\e','\x1b')
    if r[0] in OPUS112: en,pr=OPUS112[r[0]][0],[]
    else: en,pr=codes.convert(r[12],r[11] or '')
    if pr: STR_LOG.append((r[0],'skip',pr)); continue
    if '\n' in r[11]:
        en=wrap(en,g,max(width(l,g) for l in r[11].split('\n'))*1.0)
    for enc in ['utf-8','cp932']:
        try: b=j.encode(enc)
        except UnicodeEncodeError: continue
        i=-1
        while True:
            i=IMG.find(b'\0'+b+b'\0',i+1)
            if i<0: break
            o=i+1; cap=len(b)
            k=o+len(b)+1
            while k<len(IMG) and IMG[k]==0: k+=1
            cap=(k-o)-1        # bytes available before the next data, keeping one terminator
            cap=min(cap,len(b)+((-(o+len(b)+1))%4))   # never grow past the next alignment boundary
            txt=en
            nb=to_game(txt,enc,o<LAUNCHER_END)
            if len(nb)>cap:
                for long,short in SHORT.items(): txt=txt.replace(long,short)
                nb=to_game(txt,enc,o<LAUNCHER_END)
            if len(nb)>cap:
                STR_LOG.append((r[0],'no room',len(nb),cap,enc)); continue
            put(o,nb+b'\0'*(len(b)+1-len(nb)) if len(nb)<=len(b) else nb+b'\0',f'string {r[0]} {enc}')
            STR_LOG.append((r[0],'ok',enc,len(nb),cap,txt))
def ips32(patches):
    out=bytearray(b'IPS32')
    for off,new,old,note in sorted(patches):
        fo=off+0x100
        for k in range(0,len(new),0xffff):
            ch=new[k:k+0xffff]; out+=struct.pack('>IH',fo+k,len(ch))+ch
    out+=b'EEOF'; return bytes(out)
if __name__=='__main__':
    print('patches',len(P))
    import collections
    print(collections.Counter(n.split(' ')[0]+' '+n.split(' ')[1] for _,_,_,n in P))
    for l in STR_LOG:
        if l[1]!='ok': print(l)
    print(sum(1 for l in STR_LOG if l[1]=='ok'),'strings written')
    bid=bytes.fromhex('5c598e5025bf97bcec69e67213b48503')
    open(os.path.join(BUILD,'exefs.ips'),'wb').write(ips32(P))
    os.makedirs(os.path.join(REPO,'exefs'),exist_ok=True)
    open(os.path.join(REPO,'exefs',BUILD_ID+'.ips'),'wb').write(ips32(P))
    json.dump([[l[0],l[1]]+[str(x) for x in l[2:]] for l in STR_LOG],open(os.path.join(BUILD,'exe_strings.json'),'w'),ensure_ascii=False,indent=0)
