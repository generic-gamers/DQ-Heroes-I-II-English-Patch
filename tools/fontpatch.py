# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
"""Put the PS4 western font (PS4 DQH1 LINKDATA entry 47) into the Switch ASCII rows and compute advance widths."""
import numpy as np, json
from PIL import Image
PS4=np.asarray(Image.open(os.path.join(PS4_ASSETS,'ps4_47__0.png')).convert('RGBA'))
PS4B=np.asarray(Image.open(os.path.join(PS4_ASSETS,'ps4_d2_236_0.png')).convert('RGBA'))   # PS4 DQH2 font (entry 236, 36 px cells): only source of the letter AE
# The two games: accented letters, curly quotes, note and heart have their own letter codes and font cells, as on the PS4 (single byte = PS4 cell + 0x31).
# DQH1 text: that single byte (0xA1.., the unused half-width katakana of cp932). DQH2 text: the real UTF-8 characters.
EXT0=0xA0
EXT={0xA1+i:c for i,c in enumerate('ÄÖÜäöüßÇÉçàâèéêëîïôûùœºÀÂŒÈÊËÎÏÔÙÛÌìÒòÑñÁáÍíÓóÚú¿¡Øø')}
EXT.update({0xD8:'Æ',0xD9:'æ',0xDA:'’',0xDB:'”',0xDC:'‘',0xDD:'“',0xDE:'♪',0xDF:'♥'})   # 0xD8 as on the PS4 (DQH2); the rest chosen here
CODE={c:k for k,c in EXT.items()}
EXTCELL={'’':(17,2),'”':(17,3),'‘':(17,5),'“':(17,6),'♪':(18,11),'♥':(18,13)}
FALLBACK2={'–':'-','—':'-','·':'.','•':'-','→':'->'}      # the games' text only
# LAUNCHER only (third text engine, entry ('/',2)): characters that have no cell in Shift-JIS/ASCII are drawn into ASCII cells its text never uses
REMAP={'‘':'`','’':'^','é':'{','ü':'|','â':'}','ø':'~','Ü':'@','è':'$','ñ':'=','ê':'_','à':'\\'}
FALLBACK={'–':'-','ç':'c','ß':'ss','á':'a','ï':'i','—':'-','·':'.','•':'-','→':'->'}
PS4CELL={'‘':(17,5),'’':(17,2),'é':(7,13),'ü':(7,5),'â':(7,11),'ø':(10,3),'Ü':(7,2),'è':(7,12),'ñ':(9,7),'ê':(7,14),'à':(7,10)}
SLOT={v:k for k,v in REMAP.items()}          # ascii slot -> real character drawn there
def ps4_cell(ch):
    if ch in PS4CELL: r,c=PS4CELL[ch]
    else: i=ord(ch)-0x20+16; r,c=divmod(i,16)
    return PS4[r*32:(r+1)*32, c*32:(c+1)*32].astype(np.float32)
def ext_cell(ch):
    if ch in 'Ææ':
        c=8+'Ææ'.index(ch); g=Image.fromarray(PS4B[17*36:18*36,c*36:(c+1)*36],'RGBA').resize((32,32),Image.LANCZOS); return np.asarray(g).astype(np.float32)
    r,c=EXTCELL.get(ch) or divmod(CODE[ch]-0x31,16)
    return PS4[r*32:(r+1)*32, c*32:(c+1)*32].astype(np.float32)
def adv_cell(cell):
    cols=np.where(cell[:,:,3].max(0)>40)[0]; return float(cols[-1]+1+1)
# 28 Dec 2026: the PS4 advance of every letter, from the PS4 programs' own width table (tools/ps4_letter_widths.json, 32 px units).
PS4W=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ps4_letter_widths.json'),encoding='utf-8'))['widths']
def advance_game(ch):
    """The games' letters: the PS4 width; a letter the PS4 table does not have (AE / ae) keeps its measured width."""
    return PS4W[ch] if ch in PS4W else advance32(ch)
def advance32(ch):
    """Measured advance in 32-px em units: ink right edge + 2 px spacing; space 8 (launcher, and letters without a PS4 width)."""
    if ch==' ': return 8.0
    a=ps4_cell(ch)[:,:,3]; cols=np.where(a.max(0)>40)[0]
    if len(cols)==0: return 8.0
    return float(cols[-1]+1+1)
def glyph_for_slot(code):
    ch=SLOT.get(chr(code),chr(code))
    return ch, ps4_cell(ch)
FS=float(os.environ.get('DQH_FSCALE','0.8'))   # v1.05: English glyphs are drawn at this fraction of the Japanese font size
def build_row(cell_w, cell_h, em, quad=None, glyphs=None):
    quad=quad or em
    """Return an RGBA strip of 96 cells (codes 0x20..0x7F). Glyph = PS4 cell scaled to em x em, then squeezed to cell_w."""
    glyphs=glyphs or [None if i==95 else glyph_for_slot(0x20+i)[1] for i in range(96)]
    strip=np.zeros((cell_h,cell_w*len(glyphs),4),np.uint8)
    for i,g in enumerate(glyphs):
        if g is None: continue
        im=Image.fromarray(g.astype(np.uint8),'RGBA')
        # premultiplied resize
        a=np.asarray(im).astype(np.float32); pm=a.copy(); pm[:,:,:3]*=a[:,:,3:4]/255
        em2=max(1,round(em*FS)); q2=max(1,round(quad*FS)); cw2=max(1,round(cell_w*FS))
        pim=Image.fromarray(pm.clip(0,255).astype(np.uint8),'RGBA').resize((em2,em2),Image.LANCZOS).crop((0,0,q2,em2)).resize((cw2,em2),Image.LANCZOS)
        p=np.asarray(pim).astype(np.float32)
        out=np.zeros_like(p); al=p[:,:,3:4]
        out[:,:,:3]=np.where(al>0,p[:,:,:3]*255/np.maximum(al,1),255); out[:,:,3]=p[:,:,3]
        out[:,:,:3]=255   # font atlas colour is pure white
        oy=(cell_h-em2)//2 if cell_h>=em2 else 0
        strip[oy:oy+em2, i*cell_w:i*cell_w+cw2]=out.clip(0,255).astype(np.uint8)[:cell_h]
    return strip
GAMEROW=[None if i==95 else ps4_cell(chr(0x20+i)) for i in range(96)]              # the games' ASCII row: every symbol is the real one
EXTROW=[ext_cell(EXT[EXT0+k]) if EXT0+k in EXT else None for k in range(64)]
def widths_game(scale):
    """192 letter widths, index = code - 0x20: ASCII, then (from 128) the codes 0xA0..0xDF"""
    w=[0.0]*192
    for i in range(95): w[i]=round(advance_game(chr(0x20+i))*scale*FS,3)
    for k,g in enumerate(EXTROW):
        ch=EXT.get(EXT0+k)
        w[128+k]=round((PS4W[ch] if ch in PS4W else adv_cell(g))*scale*FS,3) if g is not None else round(14*scale,3)
    return w
def widths(scale):
    w=[]
    for i in range(96):
        code=0x20+i
        if code==0x7f: w.append(0.0); continue
        ch=SLOT.get(chr(code),chr(code)); w.append(round(advance32(ch)*scale*FS,3))
    return w
if __name__=='__main__':
    sv=lambda a,n: Image.fromarray(a).save(os.path.join(BUILD,n))
    sv(build_row(20,32,32,None,GAMEROW),'ascii_dqh1.png'); sv(build_row(20,32,32,None,EXTROW),'ext_dqh1.png')
    sv(build_row(24,36,36,31),'ascii_dqh2.png')                                    # launcher (quad 31/36 em)
    sv(build_row(24,36,36,None,GAMEROW),'ascii_dqh2_full.png')                     # DQH2 (v1.01: full-em quad)
    sv(build_row(36,36,36,None,EXTROW),'ext_dqh2.png')                             # DQH2 draws these as wide letters: whole 36 px cells
    json.dump({'dqh1':widths_game(1.0),'dqh2':widths_game(36/32),'launcher':widths(36/32)},open(os.path.join(BUILD,'ascii_widths.json'),'w'))
    print(widths_game(1.0)[:40])
