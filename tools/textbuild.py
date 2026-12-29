# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
"""Build English XL text tables for the Switch LINKDATA entries."""
import sys, re, struct, json, pickle, collections
from xl import TSZ, TFMT
from fontpatch import REMAP, FALLBACK, FALLBACK2, CODE
import codes
W=json.load(open(os.path.join(BUILD,'ascii_widths.json')))
GAME={'/dqh1/':dict(enc='cp932',em=32,space=10,w=W['dqh1'],tt='dqh1/LINKDATA.BIN'),
      '/dqh2/':dict(enc='utf-8',em=36,space=12,w=W['dqh2'],tt='dqh2/LINKDATA.BIN')}
ESC='\x1b'
# ---------------------------------------------------------------- XL
def xl_parse(x, enc):
    ncol=x[6]; nrow,rsz,hsz=struct.unpack_from('<HHI',x,8); types=list(x[0x10:0x10+ncol])
    rows=[]; p=hsz
    for r in range(nrow):
        row=[]; q=p
        for t in types:
            v=struct.unpack_from('<'+TFMT[t],x,q)[0]
            if t==0:
                s=hsz+v; e=x.index(b'\0',s); v=x[s:e]
            row.append(v); q+=TSZ[t]
        rows.append(row); p+=rsz
    offs=[]; q=hsz
    for r in range(nrow):
        qq=q
        for t in types:
            if t==0: offs.append(struct.unpack_from('<I',x,qq)[0])
            qq+=TSZ[t]
        q+=rsz
    align=2 if offs and all(o%2==0 for o in offs) and len(x)>hsz+nrow*rsz+sum(1 for _ in offs)*0 and any(o%4==2 for o in offs) else 1
    return dict(hdr=x[:hsz],ncol=ncol,nrow=nrow,rsz=rsz,hsz=hsz,types=types,rows=rows,align=align)
def xl_build(t):
    hdr=bytearray(t['hdr']); hsz=t['hsz']; rows_end=hsz+t['nrow']*t['rsz']
    body=bytearray(); pool=bytearray(); offs={}
    rowbytes=bytearray()
    for row in t['rows']:
        for typ,v in zip(t['types'],row):
            if typ==0:
                while (rows_end-hsz+len(pool))%t.get('align',1): pool+=b'\0'
                o=rows_end-hsz+len(pool); pool+=v+b'\0'
                rowbytes+=struct.pack('<I',o)
            else: rowbytes+=struct.pack('<'+TFMT[typ],v)
    out=bytes(hdr)+bytes(rowbytes)+bytes(pool)
    out=bytearray(out); struct.pack_into('<H',out,4,len(out)&0xffff)
    return bytes(out)
def container_parse(d):
    n=struct.unpack_from('<I',d)[0]
    pairs=[struct.unpack_from('<II',d,4+8*i) for i in range(n)]
    return pairs
def container_build(subs, orig_len_mod4=True):
    n=len(subs); hdr=4+8*n; out=bytearray(struct.pack('<I',n)); data=bytearray(); pairs=[]
    o=hdr
    for s in subs:
        o=(o+3)&~3; pairs.append((o,len(s))); o+=len(s)
    for p in pairs: out+=struct.pack('<II',*p)
    for (po,_),s in zip(pairs,subs):
        while len(out)<po: out+=b'\0'
        out+=s
    while len(out)%4: out+=b'\0'
    return bytes(out)
# ---------------------------------------------------------------- text encoding
ONEBYTE={c:chr(0xff61+k-0xa1) for c,k in CODE.items()}     # DQH1: single byte 0xA1..0xDF (written in cp932 as half-width katakana)
def to_game(s, enc, launcher=False):
    """English (with \\e notation) -> game bytes. Accented letters and curly quotes: DQH1 the one-byte codes of the PS4 font, DQH2 the real UTF-8
    characters, launcher (third text engine) the ASCII cells of fontpatch.REMAP."""
    for k,v in (FALLBACK if launcher else FALLBACK2).items(): s=s.replace(k,v)
    if launcher: s=''.join(REMAP.get(c,c) for c in s)
    elif enc!='utf-8': s=''.join(ONEBYTE.get(c,c) for c in s)
    s=s.replace('\\e',ESC)
    return s.encode(enc)
def width(s, g, args=True):
    """Pixel width (em units of the game font) of one line of game-notation text."""
    w=0.0; i=0; em=g['em']
    s2=s
    while i<len(s2):
        c=s2[i]
        if s2.startswith('\\e',i):
            code=s2[i+2:i+3]
            if code=='P': w+=em; i+=4; continue           # button icon
            if code=='M': w+=em*(2 if s2[i+3:i+4]==('U' if em==32 else 'V') else 1); i+=4; continue   # special symbol; the ellipsis (DQH1 MU, DQH2 MV) is two letters wide (measured in the game code)
            i+=3 if code=='R' else 4; continue             # colour / name codes take no width here (R has no parameter)
        m=re.match(r'%[#0-9]*([sdw])',s2[i:])
        if m:
            w+= (9*g['w'][ord('a')-32]) if m.group(1)=='s' else 3*g['w'][ord('0')-32]
            i+=len(m.group(0)); continue
        o=ord(c)
        if c==' ': w+=g['space']
        elif 32<o<127: w+=g['w'][o-32]
        elif c in CODE: w+=g['w'][CODE[c]-32]
        else: w+=em
        i+=1
    # names inserted by \eS codes
    w+=s2.count('\\eS')*7*g['w'][ord('a')-32]
    return w
def wrap(s, g, maxw):
    out=[]
    for para in s.split('\n'):
        words=para.split(' '); line=''
        for wd in words:
            cand=wd if not line else line+' '+wd
            if line and width(cand,g)>maxw:
                out.append(line); line=wd
            else: line=cand
        out.append(line)
    return '\n'.join(out)
def jp_line_width(j, g):
    best=0
    for ln in j.split('\n'):
        best=max(best,width(ln,g))
    return best
