# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
import sys, re, pickle, json, collections
from textbuild import *
import codes
H,ROWS=load_tt()
C=pickle.load(open(CACHE,'rb'))
# final English per TT id: overrides > unused translations > table
OVR={}
for ln in open(os.path.join(TRANSLATION,'overrides.tsv'),encoding='utf-8'):
    i,t=ln.rstrip('\n').split('\t',1); OVR[i]=t.lstrip('*').replace('\\n','\n')
for ln in open(os.path.join(TRANSLATION,'unused_en.tsv'),encoding='utf-8'):
    i,t=ln.rstrip('\n').split('\t',1); OVR[i]=t
# measured box widths (em) for panels whose Japanese lines are much shorter than the panel
BOX_EM={'TT-02855':15,'TT-02851':15}
# v1.16: DQH1 legal notice, one row per screen line; every row may be as wide as the widest Japanese row (32 em)
BOX_EM.update({'TT-%05d'%n:30.7 for n in range(2820,2832)})
# v1.02: extra columns (short names, sort keys, alternate skill names) filled from the PS4 cell at the same row/column
import json as _json, os as _os
JPRE=re.compile('[\u3040-\u30ff\u4e00-\u9fff\uff01-\uff5e]')
FILL=collections.defaultdict(dict)
_fp=os.path.join(TRANSLATION,'fillcols.json')
if _os.path.exists(_fp):
    for game,e,xl,ri,ci,jp,pe in _json.load(open(_fp,encoding='utf-8')): FILL[(game,e,xl)][(ri,ci)]=pe
# v1.07: DQH1 title-menu labels were as wide as the menu frame ("Create Adventure Log" touched the right border); shorter wording.
# v1.23: PS4 exactness rule: the DQH1 title menu uses the full PS4 labels (the v1.07 shortening was removed); the label size is handled in the executable
# v1.11: Switch lines re-paired with the correct PS4 lines (and Switch-only lines translated): id -> [text, already_in_Switch_notation]
PAIRFIX={}
_pf=os.path.join(TRANSLATION,'pairfix.json')
if os.path.exists(_pf): PAIRFIX=json.load(open(_pf,encoding='utf-8'))
def final_english(r):
    t,rd=_final_english(r)
    # v1.23: no capitalisation changes; PS4 spelling and capitalisation are used exactly
    return t,rd
# v1.12: Switch-only lines retranslated by Opus and independently reviewed (id -> [text, True]); official PS4 lines are not in it
OPUS112={}
_op=os.path.join(TRANSLATION,'opus_v112.json')
if os.path.exists(_op): OPUS112=json.load(open(_op,encoding='utf-8'))
HAND=set(ln.split('\t',1)[0] for ln in open(os.path.join(TRANSLATION,'overrides.tsv'),encoding='utf-8'))
# v1.16: lines shortened so they fit their box (layout audit); these win over every other source
FIT116={}
_ft=os.path.join(TRANSLATION,'fit_v116.json')
if os.path.exists(_ft): FIT116=json.load(open(_ft,encoding='utf-8'))
# v1.18: Ragnar McRyan's Switch-only lines in his DQ IV (DS) Scots brogue; checked against the v1.16 box fits; win over everything
RAGNAR118={}
_rg=os.path.join(TRANSLATION,'ragnar_brogue_v118.json')
if os.path.exists(_rg): RAGNAR118=json.load(open(_rg,encoding='utf-8'))
# v1.18: Healix's Switch-only lines in the healslime voice of DQ Heroes' Healix / DQ IV's Healie (goo puns, (slurp), eager 'sir' mode)
_hx=os.path.join(TRANSLATION,'healix_slime_v118.json')
if os.path.exists(_hx): RAGNAR118.update(json.load(open(_hx,encoding='utf-8')))
# v1.19: in the Switch-only Ragnar episode his healslime companion is called Healie (user ruling), also in Ragnar's 'Call Healie' skill
_hl=os.path.join(TRANSLATION,'healie_name_v119.json')
if os.path.exists(_hl): RAGNAR118.update(json.load(open(_hl,encoding='utf-8')))
# v1.20/v1.22: Healie is used only for the Switch-only content (Ragnar's companion); every official PS4 line keeps the PS4 name Healix (healie_name_v120.json now holds the 4 Switch-only rows it covers)
_h20=os.path.join(TRANSLATION,'healie_name_v120.json')
if os.path.exists(_h20): RAGNAR118.update(json.load(open(_h20,encoding='utf-8')))
# v1.21: slots that were widened in the executable now carry the full PS4 English text (see dqh2_slots.py)
_p21=os.path.join(TRANSLATION,'ps4_full_v121.json')
if os.path.exists(_p21): RAGNAR118.update(json.load(open(_p21,encoding='utf-8')))
# v1.22: DQH2 title menu: the frame is as wide as the longest label plus the left padding, so the full PS4 labels touched the right border; two trailing spaces (about 21 px) give the same margin on the right
_p22=os.path.join(TRANSLATION,'menu_pad_v122.json')
# v1.23: no trailing-space padding (text must equal the PS4 text); label size is handled in the executable instead
#if os.path.exists(_p22): RAGNAR118.update(json.load(open(_p22,encoding='utf-8')))
# v1.23: exact PS4 text, pinned per row and independent of which translation table is loaded: official subtitle lines that were never shown,
# official lines found by row-by-row alignment with the PS4 files, and the official lines that v1.16 had shortened. Wins over every other source.
PS4EXACT={}
_px=os.path.join(TRANSLATION,'ps4_exact_v123.json')
if os.path.exists(_px): PS4EXACT=json.load(open(_px,encoding='utf-8'))
# the copyright and streaming notices are drawn one table row per screen line: the PS4 wording is spread over those rows (whole notice in the first row = drawn over the lines below it)
_NOTICE=json.load(open(os.path.join(TRANSLATION,'ps4_notice_rows_v123.json'),encoding='utf-8'))
PS4EXACT.update({k:[v,False] for k,v in _NOTICE.items() if v})
# v1.23: messages with PS4 name forms (a/an, the, plurals, one/many): filled in by the routine in tools/namefmt, see name_forms.py
import name_forms as NF
NAMEMSG=json.load(open(os.path.join(TRANSLATION,'ps4_name_messages_v123.json'),encoding='utf-8')) if os.environ.get('DQH_NAMEFORMS','1')=='1' else {}
NFORMS={p:NF.load_forms(p) for p in ('/dqh1/','/dqh2/')}
NAMEOUT=[]
# v1.25: PS4 English with the Switch service names and features (PSN / Sony Entertainment Network -> Nintendo Account, online ID -> nickname,
# wireless controller -> controller) and the Switch-only agreement lines; already in Switch notation, wins over every other source
SWITCHTERMS={k:v for k,v in json.load(open(os.path.join(TRANSLATION,'switch_terms_v125.json'),encoding='utf-8')).items() if not k.startswith('_')}
def _final_english(r):
    if r[0] in SWITCHTERMS: return SWITCHTERMS[r[0]], True
    if r[0] in PS4EXACT: t,rd=PS4EXACT[r[0]]; return t, bool(rd)
    if r[0] in RAGNAR118: return RAGNAR118[r[0]], True
    # v1.23: rows that have official PS4 English are never reworded to fit; fit_v116 only applies to the patch's own translations
    if r[0] in FIT116 and not str(r[13]).startswith(('PS4','Translation memory')): return FIT116[r[0]], True
    # hand overrides win; the v1.12 reviewed translations replace the older unused_en.tsv drafts
    if r[0] in OPUS112 and r[0] not in HAND: return OPUS112[r[0]][0], True
    if r[0] in OVR: return OVR[r[0]], True       # already in Switch notation
    if r[0] in PAIRFIX: t,rd=PAIRFIX[r[0]]; return t, bool(rd)
    return r[12], False
IDX=collections.defaultdict(list)
for r in ROWS:
    f=str(r[4])
    if f in ('dqh1/LINKDATA.BIN','dqh2/LINKDATA.BIN') and r[5] is not None and r[6] is not None:
        IDX[(f,int(r[5]),int(r[6]),int(r[7]))].append(r)
# v1.04: cutscene subtitles (dqh1 entry 101, dqh2 entry 917) are drawn on one line centred on the screen and are not wrapped by
# the game. Japanese lines are at most 1024 (DQH1) / 1116 (DQH2) glyph units wide; longer English ran off both screen edges.
# They are now split into balanced lines no wider than 1.05 x the widest Japanese line.
FAC=float(os.environ.get("DQH_FAC","0.95"))   # v1.07: 0.98 -> 0.95 (right-hand margin)
WIDEN_EM=float(os.environ.get("DQH_WIDEN","23"))
SUBLIM={'/dqh1/':1075,'/dqh2/':1170}
def pre_is_sub(pre,e): return (pre,e) in (('/dqh1/',101),('/dqh2/',917))
def wrap_subtitle(s,g,lim):
    if '\n' in s: return wrap(s,g,lim)
    tot=width(s,g); n=max(1,int(-(-tot//lim)))
    L=lim
    # smallest limit (>= total/n) that still fits in n lines, so the lines come out balanced
    lo=tot/n
    for k in range(40):
        t=lo+(lim-lo)*k/39
        if wrap(s,g,t).count('\n')+1<=n: L=t; break
    return wrap(s,g,L)
def esc(b,enc): return b.decode(enc,'replace').replace(ESC,'\\e')
# v1.16: columns whose rows all appear in one window type (see docs/TECHNICAL.md, layout audit)
SAME_WINDOW={('/dqh1/',3,2),('/dqh1/',4,0),('/dqh1/',6,0),('/dqh1/',7,2),('/dqh1/',10,1)}
DQH2_FIXED=set()
# v1.16: DQH1 ally defeat cries (entry 6, column 1) sit in the same two-line balloon as column 0 but had no breaks
WRAP_COLS={('/dqh1/',6,1):2}
BOXW1={'TT-09626','TT-09669'}   # full column width instead of 96%
PS4BREAKS=os.environ.get('DQH_PS4BREAKS','1')=='1'
KEEP_WRAP=set()                       # rows shown in windows without PS4 wrapping (hero select descriptions), filled below
PS4_EMPTY={'TT-02550','TT-02621','TT-19669','TT-19678','TT-02608','TT-02630','TT-02634','TT-19732'}|{k for k,v in _NOTICE.items() if not v}   # unit suffixes (points, types): empty in the PS4 files (dqh1 entry 1 rows 2811, 2882; dqh2 entry 146 rows 856, 865)
LOG=[]; PROB=[]; AUD=[]   # v1.16: layout audit records (see audit_layout.py)
for _r in ROWS:
    pass   # 28 Dec 2026: hero select descriptions (rows 1028, 1029) no longer kept wrapped: the game wraps them as PS4 0xb3a150 (tools/dqh2_ps4text tab.c 0xad6884)
# after test_26a: lines without PS4 text also lose the hand-made breaks, because their windows wrap by themselves (the PS4 lines in the same columns have none).
# Kept: entry 36 rows whose window is not known to wrap (hero descriptions, item count, two control notes, "has been destroyed").
KEEP_HAND={_r[0] for _r in ROWS if str(_r[4])=='dqh2/LINKDATA.BIN' and str(_r[5])=='36' and _r[7] is not None and int(_r[7]) in (798,1179,1180,1304)}   # 28 Dec 2026: 1028, 1029 removed (see above)
def build_entry(pre,e):
    g=GAME[pre]; enc=g['enc']; d=C[pre][e]; subs=[]; changed=0
    pairs=container_parse(d)
    tables=[]
    for ti,(o,s) in enumerate(pairs):
        x=d[o:o+s]
        tables.append(xl_parse(x,enc) if x[:4]==b'XL\x13\x00' else x)
    # pass 1: box width per (table, column) from Japanese multi-line cells
    boxw={}; maxl={}; multi=collections.Counter(); xlno=-1
    xl_index={}
    for ti,t in enumerate(tables):
        if isinstance(t,bytes): continue
        xlno+=1; xl_index[ti]=xlno
        for row in t['rows']:
            for ci,(typ,v) in enumerate(zip(t['types'],row)):
                if typ!=0 or not v: continue
                j=esc(v,enc).replace('\r\n','\n')
                if '\n' in j: multi[(ti,ci)]+=1
                maxl[(ti,ci)]=max(maxl.get((ti,ci),0),j.count('\n')+1)
                boxw[(ti,ci)]=max(boxw.get((ti,ci),0),jp_line_width(j,g))
    # pass 2: replace strings
    for ti,t in enumerate(tables):
        if isinstance(t,bytes): subs.append(t); continue
        tno=xl_index[ti]
        for ri,row in enumerate(t['rows']):
            cands=list(IDX.get((g['tt'],e,tno,ri),[]))
            for ci,(typ,v) in enumerate(zip(t['types'],row)):
                if typ!=0 or not v: continue
                j0=esc(v,enc); crlf='\r\n' in j0; j=j0.replace('\r\n','\n')
                m=[r for r in cands if (r[11] or '').replace('\r\n','\n')==j or (r[11] or '')==j0]
                if not m: continue
                r=m[0]; cands.remove(r)
                en,ready=final_english(r)
                if not en or str(r[13]).startswith('Not applicable'): continue
                if ready: sw,pr=en,[]
                else: sw,pr=codes.convert(en,j)
                if pr: PROB.append((r[0],pr)); continue
                sw=sw.replace('\r',''); sw_in=sw
                if pre=='/dqh1/' and e==10 and ci==2 and '\n' in sw and not PS4BREAKS:
                    # v1.16: DQH1 letter sign-off. The Japanese is one line (the sender); the PS4 English used two
                    # ("Yours sincerely,\nThe Stonecloud Postmistress"). One line now: both parts when they fit, else the sender.
                    one=sw.replace('\n',' ')
                    sw=one if width(one,g)<=boxw.get((ti,ci),0)*0.96 else sw.split('\n')[-1]
                jclean=re.sub(r'\\e.|\x1b.','',j)
                # v1.04: short single-line Japanese labels (menu items, names, place names) are never wrapped.
                # A second line overlapped the next menu row (e.g. "Create Adventure / Log" over "Delete").
                label=('\n' not in j and '\n' not in sw and len(jclean)<14 and not re.search(r'[。！？!?…」』）)♪]\s*$',jclean)
                       and len(re.sub(r'\\e..|\x1b..','',sw))<=40 and not re.search(r'[.!?…’”]\s*$',sw))
                kind='label' if label else 'plain'; cap=top=None
                if pre=='/dqh1/' and e!=10 and not pre_is_sub(pre,e): assert '\n\\eR' not in sw,r[0]; sw=sw.replace('\n','\n\\eR')
                if pre_is_sub(pre,e):
                    if not (PS4BREAKS and pre=='/dqh1/'): sw=wrap_subtitle(sw,g,SUBLIM[pre])      # DQH1: the program breaks them at the PS4 width (1632)
                    kind='sub'
                elif label: pass
                elif pre=='/dqh2/' and '\n' not in j and '\n' not in sw and (e,tno,ci) not in DQH2_FIXED:
                    # v1.16: a one-line Japanese string in DQH2 is left unbroken. DQH2 windows either wrap at their own width
                    # (wrap flag, word wrap since v1.10) or shrink the text to fit, so nothing is lost; a hand break could add a
                    # line the window has no room for.
                    kind='engine'
                elif multi[(ti,ci)] or '\n' in sw or (pre,e,ci) in WRAP_COLS:
                    # v1.01: wrap to this string's own Japanese line width (+15%, never past a 26-em box);
                    # v1.00 used the widest line in the whole column, which overflowed message boxes.
                    wj=max(jp_line_width(j,g),6*g['em'])
                    # v1.05: start just inside this string's own Japanese line width (a line wider than the message area is
                    # clipped, which cut sentences off). A box shows only as many lines as the Japanese text used (at least 3 when the
                    # Japanese used 2 or more), so when the English needs more lines the limit is widened step by step, up to
                    # the widest Japanese line seen in the same column (that width is known to fit the box).
                    lim=wj*FAC
                    jl=j.count('\n')+1; cap=max(jl,3) if jl>=2 else jl
                    # v1.16: in tables where every row of a column is shown in the same window (dialogue, objectives, letters,
                    # descriptions), that window holds as many lines as the longest Japanese text of the column.
                    if (pre,e,ci) in WRAP_COLS: cap=WRAP_COLS[(pre,e,ci)]
                    if (pre,e,tno,ci) in SAME_WINDOW or (pre,e,ci) in SAME_WINDOW: cap=max(cap,maxl[(ti,ci)])
                    if r[0] in BOX_EM: lim=BOX_EM[r[0]]*g['em']; cap=99
                    top=max(lim,min(boxw.get((ti,ci),wj)*0.96,WIDEN_EM*g['em']))   # v1.07: never widen to the full box width
                    if r[0] in BOXW1: top=boxw[(ti,ci)]
                    wl=lim; out=wrap(sw,g,wl)
                    while out.count('\n')+1>cap and wl<top:
                        wl=min(top,wl+0.02*g['em']); out=wrap(sw,g,wl)
                    sw=out; kind='wrap'
                # v1.07: the game sizes a text object by counting glyphs while skipping line breaks (measure fn 0x8b5e4c), but its
                # draw loop spends one step on every character including the line breaks, so the LAST n characters of an n-break
                # string were never drawn ("...save slo"). Trailing spaces make up the difference; escape codes get a margin too.
                # v1.23 (DQH_PS4BREAKS=1, needs the DQH2 text engine in tools/dqh2_ps4text): official DQH2 lines keep only the line breaks of the
                # PS4 text; the game wraps them at the PS4 widths. No padding spaces in DQH2 (nothing is cut by a letter count any more).
                if PS4BREAKS and pre=='/dqh2/':
                    if (str(r[13]).startswith(('PS4','Translation memory')) or (r[0] in PS4EXACT and not PS4EXACT[r[0]][1])) and r[0] not in KEEP_WRAP: sw=sw_in; kind='ps4'
                    elif kind=='wrap' and r[0] not in KEEP_HAND: sw=sw_in; kind='nobreak'
                # DQH1 (needs the PS4 widths in tools/namefmt/wrap1.h): the same, only the line breaks of the PS4 text. There a break that belongs to the
                # text is followed by the invisible colour code \\eR.
                if PS4BREAKS and pre=='/dqh1/' and kind in ('wrap','plain') and '\n' in sw_in+sw: sw=sw_in.replace('\n','\n\\eR'); kind='nobreak'
                if r[0] in PS4_EMPTY: sw=''
                AUD.append((r[0],pre,e,tno,ri,ci,kind,j,sw,cap,top,boxw.get((ti,ci),0),multi[(ti,ci)],maxl.get((ti,ci),1),sw_in))
                if not (PS4BREAKS and pre=='/dqh2/') and not pre_is_sub(pre,e) and not label and ('\n' in sw or '\\e' in sw):
                    sw=sw+' '*((0 if os.environ.get('DQH_S10','1')=='1' else sw.count('\n'))+3*sw.count('\\e'))   # v1.23: no break padding once the measurer counts breaks (DQH_S10=1)
                if r[0] in NAMEMSG:
                    en2,order=NAMEMSG[r[0]][:2]; ja=(NAMEMSG[r[0]]+[j])[2]; msg,pr=NF.encode(en2.replace('\r','').replace('\n','\n\\eR' if PS4BREAKS and pre=='/dqh1/' else '\n'),ja,order,pre=='/dqh2/')   # third value: arguments where the program change passes others
                    if pr: PROB.append((r[0],pr)); continue
                    lim2=0
                    if pre=='/dqh1/' and kind=='wrap':
                        # same width rule as above, on a typical filled-in message (platinum sword, three of it); a message that is one line in Japanese is never broken
                        def nl(nm,lim): return NF.lines(NF.render(msg,[nm if c=='s' else 3 for c in NF.jp_args(ja)],NFORMS[pre]),lim,g['w']).count('\n')+1
                        lim2=lim
                        while nl('platinum sword',lim2)>cap and lim2<top: lim2=min(top,lim2+0.02*g['em'])
                        if jl==1: lim2=0
                    msg=msg[2:]+(' '*(3*msg.count('\\e')) if pre=='/dqh1/' and not label else '')
                    b=b'\x02'+bytes([0x21+min(-int(-lim2//10),93)])+to_game(msg,enc); row[ci]=b; changed+=1
                    LOG.append((r[0],pre,e,tno,ri,ci,msg)); NAMEOUT.append((r[0],pre,e,tno,ri,ci,b,NF.jp_args(ja),sw,cap)); continue
                if crlf: sw=sw.replace('\n','\r\n')
                try: b=to_game(sw,enc)
                except UnicodeEncodeError as ex:
                    PROB.append((r[0],['encode '+str(ex)[:60]])); continue
                row[ci]=b; changed+=1
                LOG.append((r[0],pre,e,tno,ri,ci,sw))
        for (ri,ci),pe in FILL.get((g['tt'][:4],e,tno),{}).items():
            row=t['rows'][ri]
            if row[ci] and JPRE.search(row[ci].decode(enc,'replace')):
                jj=esc(row[ci],enc)
                sw,pr=codes.convert(pe.replace('\x1b','\\e'),jj)
                if pr: PROB.append(('FILL',e,tno,ri,ci,pr)); continue
                sw={('/dqh2/',19,18,1):'crystal shard',('/dqh2/',19,19,1):'handmade medal'}.get((pre,e,ri,ci),sw)   # sort names of Switch-only items (the PS4 rows with these numbers are other items)
                row[ci]=to_game(sw,enc); changed+=1; LOG.append(('FILL',pre,e,tno,ri,ci,sw))
        subs.append(xl_build(t))
    return container_build(subs), changed
NAME_ENTRIES={'/dqh1/':[3],'/dqh2/':[3,4,5,6,7,12,13,14,15,16,17,18,19]}
def add_name_forms(pre,OUT):
    """v1.23: the PS4 forms of each name behind the name in its table cell (after the terminating zero, so lists read the same text)."""
    enc=GAME[pre]['enc']; eb=lambda x: to_game(x,enc); F={eb(k).lower():(k,f) for k,f in NFORMS[pre].items()}; RNG={}; n=0
    for e in NAME_ENTRIES[pre]:
        d=OUT.get((pre,e),C[pre].get(e))
        if d is None: continue
        pairs=container_parse(d); subs=[d[o:o+k] for o,k in pairs]; t=xl_parse(subs[0],enc); hit=[]
        before=[list(r) for r in t['rows']]
        for ri,row in enumerate(t['rows']):
            if t['types'][0]==0 and row[0] and row[0].lower() in F: row[0]=NF.table_name(row[0],F[row[0].lower()][1],lambda x,b=row[0],p=F[row[0].lower()][1]['plain']: b if x==b else eb(x)); hit.append(ri)
        if not hit: continue
        subs[0]=xl_build(t); assert xl_parse(subs[0],enc)['rows']==before,(pre,e,'a name changed')
        OUT[(pre,e)]=container_build(subs); RNG[e]=hit; n+=len(hit)
    print(pre,'names with PS4 forms',n,{e:(len(v),v[0],v[-1]) for e,v in RNG.items()}); return RNG
DUBT={}
def add_subtitle_events(pre,OUT):
    """v1.23: PS4 subtitle lines without a Switch row (tools/subtitle_events.py); also writes the timing table entry."""
    import subtitle_events as SE
    G=SE.GAMES[pre]; EV=json.load(open(os.path.join(TRANSLATION,'ps4_subtitle_events_v123.json'),encoding='utf-8'))[pre]
    if G['timing'] not in C[pre]: raise SystemExit('entry %d of %s missing: run extract_entries.py again'%(G['timing'],pre))
    g=GAME[pre]; d=OUT[(pre,G['text'])]; subs=[xl_parse(d[o:o+n],g['enc']) for o,n in container_parse(d)]; t=subs[0]
    def enc(x):
        s,p=codes.convert(x,''); assert not p,(x,p)
        if not PS4BREAKS: s=wrap_subtitle(s,g,SUBLIM[pre])
        return to_game(s,g['enc'])
    tx,rr,log,order=SE.relayout(pre,[r[0] for r in t['rows']],SE.recs(C[pre][G['timing']],pre),EV,enc)
    for r,b in zip(t['rows'],tx): r[0]=b
    OUT[(pre,G['text'])]=container_build([xl_build(t)]+[xl_build(x) for x in subs[1:]])
    OUT[(pre,G['timing'])]=SE.put(C[pre][G['timing']],pre,rr)
    # Dub edition: English voices, so the PS4 English subtitles with their own display times; used by assemble_patch.py for the Dub only
    EN=json.load(open(os.path.join(TRANSLATION,'ps4_subtitle_times_en_v123.json'),encoding='utf-8'))[pre]
    dx,dr,dl=SE.dub_table(pre,rr,order,EN,EV,enc); u=[r[0] for r in t['rows']]
    for i,b in enumerate(dx): t['rows'][i][0]=b
    DUBT[(pre,G['text'])]=container_build([xl_build(t)]+[xl_build(x) for x in subs[1:]]); DUBT[(pre,G['timing'])]=SE.put(C[pre][G['timing']],pre,dr)
    print(pre,'Dub subtitles: rows',len(dx),'same text as Undub',sum(a==b for a,b in zip(u,dx)),'empty',sum(not b for b in dx),'never shown on PS4',dl)
    print(pre,'subtitle lines added',len(log)); return log,order
if __name__=='__main__':
    OUT={}
    for pre,es in [('/dqh1/',[3,4,5,6,7,8,9,10,79,100,101]),('/dqh2/',list(range(3,52))+[916,917])]:
        for e in es:
            if e not in C[pre]: continue
            nb,ch=build_entry(pre,e)
            if ch: OUT[(pre,e)]=nb
            print(pre,e,'changed',ch)
    for pre in ('/dqh1/','/dqh2/'): add_subtitle_events(pre,OUT)
    if NAMEMSG:
        rng={pre:add_name_forms(pre,OUT) for pre in ('/dqh1/','/dqh2/')}
        import re as _re                                   # the routine only searches the rows listed in namefmt/name_ranges.h
        hp=os.path.join(os.path.dirname(os.path.abspath(__file__)),'namefmt','name_ranges.h'); base={'/dqh1/':lambda e:0x38,'/dqh2/':lambda e:2288+16*(e-3)}
        if os.environ.get('DQH_WRITE_RANGES')=='1':
            def grp(v):
                o=[[v[0],v[0]]]
                for r in v[1:]:
                    if r-o[-1][1]>12: o.append([r,r])
                    else: o[-1][1]=r
                return o
            open(hp,'w').write('// written by assemble_text.py (DQH_WRITE_RANGES=1): {text table offset, first row, last row} of the name lists\n'+''.join('static const u16 %s[][3]={%s,{0}};\n'%(nm,','.join('{%d,%d,%d}'%(base[pre](e),a,b) for e,v in rng[pre].items() for a,b in grp(v))) for pre,nm in (('/dqh1/','R1'),('/dqh2/','R2'))))
        hd=open(hp).read()
        for pre,nm in (('/dqh1/','R1'),('/dqh2/','R2')):
            L=[tuple(map(int,x)) for x in _re.findall(r'\{(\d+),(\d+),(\d+)\}',hd.split(nm+'[]')[1].split(';')[0])]
            for e,v in rng[pre].items():
                for r in v: assert any(o==base[pre](e) and a<=r<=b for o,a,b in L),(pre,e,r,'not in name_ranges.h')
        pickle.dump(NAMEOUT,open(os.path.join(BUILD,'name_messages.pkl'),'wb')); print('messages with PS4 name forms',len(NAMEOUT))
    pickle.dump(OUT,open(os.path.join(BUILD,'text_entries.pkl'),'wb'))
    pickle.dump(DUBT,open(os.path.join(BUILD,'dub_subtitle_entries.pkl'),'wb'))
    pickle.dump(LOG,open(os.path.join(BUILD,'text_log.pkl'),'wb'))
    print('strings',len(LOG),'problems',len(PROB))
    print(collections.Counter(p[1][0][:40] for p in PROB).most_common(10))
    pickle.dump(PROB,open(os.path.join(BUILD,'text_prob.pkl'),'wb'))
    pickle.dump(AUD,open(os.path.join(BUILD,'text_aud.pkl'),'wb'))
