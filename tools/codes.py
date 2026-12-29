# SPDX-License-Identifier: GPL-3.0-or-later
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *
"""Convert PS4 English control codes to the Switch (Japanese build) code set and validate placeholders."""
import re
PH=re.compile(r'%[#0-9]*[sdw]')
def jp_placeholders(j): return [m.group(0)[-1] for m in PH.finditer(j)]
def jp_scodes(j): return set(re.findall(r'\\eS(\d)',j))
PRON={('he','she'):'they',('him','her'):'them',('his','her'):'their',('himself','herself'):'themself',
      ("'im","'er"):"'em",('guy','gal'):'pal',('young man','young lady'):'my friend',
      ('young gentleman','young lady'):'young hero',('sir','lady'):'friend',('he','she','it'):'they',
      ('his','her','its'):'their',('him','her','it'):'them'}
VERB={' already has':' already have',' has':' have',' is':' are',' owns':' own',' was':' were',' sets':' set',' steels':' steel',' reaches':' reach'}
def _gender(*alts):
    alts=tuple(a for a in alts)
    k=tuple(a.strip() for a in alts)
    if k in PRON: return PRON[k], k[0] in ('he',)
    if k[:2] in PRON and len(k)==3: return PRON[k[:2]], k[0]=='he'
    return alts[0], False
def resolve_E(s):
    s=re.sub(r'\\eE5..(.*?)\\eE6..(.*?)\\eE7..',lambda m:m.group(2),s)      # number: plural branch
    s=re.sub(r'\\eEH..(.*?)\\eEI..(.*?)\\eEJ..',lambda m:m.group(2),s)      # string arg: singular
    s=re.sub(r'\\eEK..(.*?)\\eEL..(.*?)\\eEM..',lambda m:m.group(2),s)
    s=re.sub(r'\\eE8..(.*?)\\eE9..(.*?)\\eEA..',lambda m:m.group(2),s)      # an/a: 'a'
    def g3(m):
        rep,subj=_gender(m.group(1),m.group(2),m.group(3)); return rep+('\x02' if subj else '')
    s=re.sub(r'\\eE0..(.*?)\\eE1..(.*?)\\eE2..(.*?)\\eE4..',g3,s)
    def g2(m):
        rep,subj=_gender(m.group(1),m.group(2)); return rep+('\x02' if subj else '')
    s=re.sub(r'\\eE0..(.*?)\\eE3..(.*?)\\eE4..',g2,s)
    # subject 'they' takes plural verb
    def vf(m):
        w=m.group(1)
        for a,b in VERB.items():
            if w.startswith(a): return b+w[len(a):]
        return w
    s=re.sub(r'\x02( already has| has| is| owns| was| sets| steels| reaches)',lambda m:vf(m),s)
    s=s.replace('\x02','')
    return s
def convert(en, jp):
    """Return (switch_text, problems)."""
    prob=[]
    s=en
    s=s.replace('\\eFG','!').replace('\\eFH','?').replace('\\eFI',':').replace('\\eFK','%%').replace('\\eFL',' ')
    s=re.sub(r'\\eF[0-9A-Z]','',s)
    s=resolve_E(s)
    if re.search(r'\\eE',s): prob.append('gender/grammar code')
    jpP=jp_placeholders(jp); S=jp_scodes(jp); jpFull=[m.group(0) for m in PH.finditer(jp)]
    # name codes \eI<t><k><c>
    order=[]   # string args in order of appearance
    allI=re.findall(r'\\eI(.)(.)(.)',s)
    nS=sum(1 for p in jpP if p=='s')
    plain=[x for x in allI if not (x[0]=='0' and x[1].isdigit() and x[1] in S)]
    extra=len(plain)-nS          # PS4 adds the speaker/leader name where Japanese has none
    def rep_I(m):
        nonlocal extra
        t,k,c=m.group(1),m.group(2),m.group(3)
        if t=='0' and k.isdigit() and k in S: return '\\eS'+k
        if extra>0 and t=='0' and k in '0123': extra-=1; return '\\eS'+k
        order.append((t,k,c)); return '\x00I%d\x00'%(len(order)-1)
    s=re.sub(r'\\eI(.)(.)(.)',rep_I,s)
    gidx=[]
    def rep_G(m):
        n=m.group(1)
        gidx.append(int(n) if n.isdigit() else -1); return '\x00G%d\x00'%(len(gidx)-1)
    s=re.sub(r'\\eGR?(\d)',rep_G,s)
    # build the placeholder sequence the English now implies, matched to Japanese types in order
    jp_s=[i for i,p in enumerate(jpP) if p=='s']; jp_n=[i for i,p in enumerate(jpP) if p in 'dw']
    pos={}
    if len(order)>len(jp_s): prob.append(f'more string args in EN ({len(order)}) than JP ({len(jp_s)})')
    for i,key in enumerate(order[:len(jp_s)]): pos[('I',i)]=jp_s[i]
    # numbers: G index n -> n-th numeric placeholder
    for i,n in enumerate(gidx):
        if 0<=n<len(jpP) and jpP[n] in 'dw': pos[('G',i)]=n          # G<n> = overall argument position
        elif i<len(jp_n): pos[('G',i)]=jp_n[i]                       # fall back to order of numbers
        else: prob.append(f'number arg G{n} has no JP numeric placeholder')
    # sequence check
    seq=[]
    for m in re.finditer(r'\x00([IG])(\d+)\x00',s):
        seq.append(pos.get((m.group(1),int(m.group(2))),-1))
    # existing printf placeholders already in EN (Claude translations)
    def out(m):
        p=pos.get((m.group(1),int(m.group(2))),-1)
        return jpFull[p] if p>=0 else '\x01'
    s2=re.sub(r'\x00([IG])(\d+)\x00',out,s)
    if '\x01' in s2: prob.append('unmapped placeholder')
    k=[0]
    def align(m):
        i=k[0]; k[0]+=1
        if i<len(jpFull) and jpFull[i][-1] in ('dw' if m.group(0)[-1] in 'dw' else 's'): return jpFull[i]
        return m.group(0)
    s2=PH.sub(align,s2)
    enP=[m.group(0)[-1] for m in PH.finditer(s2)]
    if enP!=jpP[:len(enP)]: prob.append(f'placeholder order EN {enP} vs JP {jpP}')
    if re.search(r'\\e[^CRPSMK]',s2): prob.append('leftover code '+','.join(set(re.findall(r'\\e.',s2))))
    return s2, prob
