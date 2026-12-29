# SPDX-License-Identifier: GPL-3.0-or-later
"""Articles, plurals and one/many wording as on the PS4 (docs/Names_and_Plurals_Plan.md).

The PS4 text picks name forms with codes; the Switch program only fills %s and %d. encode() turns a PS4 line into a compact message for
the routine in tools/namefmt (byte 0x02 first), render() is the reference version of that routine, load_forms() reads the PS4 forms.
PS4 rules (DQH2 PS4 program 0x5147d0, 0x515360, 0x315400): \\eI<form><type><slot>: 0 name, 1 plural, 6 the+name, 7 the+plural,
8 a/an+name, 9 some+plural. \\eE5 one (number below 2) \\eE6 else \\eE7 end; \\eEH plural noun, \\eEI, \\eEJ; \\eE8 vowel, \\eE9, \\eEA;
\\eE0 male \\eE1 female \\eE2 neuter \\eE3 else \\eE4 end; \\eF4 capital letter next.

Message bytes: 02, line width (21 = no line breaks, else 21 + width in 10 px of a 32 px letter), then text with 03 form arg = name; 04 arg = number; 05 test arg = if; 06 else; 07 end; 0B capital. arg = '0'+position in the call.
Argument '@' (order value 16): the character the player controls, '!': the chosen hero (DQH2 only); they need no value from the call.
Tests: '5' number < 2, 'H' plural noun, '8' vowel, 'M' male, 'F' female."""
import re,json,os
HERE=os.path.dirname(os.path.abspath(__file__))
CODE=re.compile(r'\\e(E...|I...|GR\d|G\d|F.|C.|M.|S\d|R|P..?)|%[-0-9.]*[dsw]')
OPEN={'0':'M','5':'5','8':'8','H':'H','K':'M'}; ELIF={'1':'F','2':'N'}; ELSE='369IL'; END='47AJM'
def load_forms(game,path=None):
    T=os.path.join(HERE,'..','translation'); d=json.load(open(path or os.path.join(T,'switch_name_forms_v123.json'),encoding='utf-8'))[game]   # names without PS4 forms in this game
    if not path: d.update(json.load(open(os.path.join(T,'ps4_name_forms_v123.json'),encoding='utf-8'))[game])
    return {k.lower():dict(plain=k,a=v[0],the=v[1],plural=v[2],gender=v[3],vowel=v[4],isplural=v[5]) for k,v in d.items()}
def jp_args(jp): return [m.group(0)[-1] for m in re.finditer(r'%[-0-9.]*[dsw]',jp.replace('%%',''))]
def encode(en,jp,order=None,hero=False):
    """en: PS4 text with \\e codes, jp: Switch Japanese. order: optional {code key: argument} for lines whose word order differs.
    Returns (bytes-as-str with control characters, problems)."""
    A=jp_args(jp); S=[i for i,c in enumerate(A) if c=='s']; N=[i for i,c in enumerate(A) if c in 'dw']; prob=[]
    names=[]; nums=[]; order=order or {}
    # numbers: a one/many test and the number printed inside it are the same argument
    toks=[]; p=0
    for m in CODE.finditer(en):
        if m.start()>p: toks.append(en[p:m.start()])
        toks.append((m.group(0),)); p=m.end()
    toks.append(en[p:])
    def nam(k):
        if k in order: return order[k]
        if k not in names: names.append(k)
        i=names.index(k); 
        if i>=len(S): prob.append('no name argument for '+k); return 0
        return S[i]
    def num(k):
        if k in order: return order[k]
        if k not in nums: nums.append(k)
        i=nums.index(k)
        if i>=len(N): prob.append('no number argument for '+k); return 0
        return N[i]
    jpS=set(re.findall(r'\\eS(\d)',jp)); out=''; st=[]; numctx=[]
    for t in toks:
        if isinstance(t,str): out+=t; continue
        t=t[0]
        if t[0]=='%':
            if t[-1]=='s': out+='\x030'+chr(48+nam('%s%d'%(t[-1],sum(k.startswith('%s') for k in names))))
            else: out+='\x04'+chr(48+num(numctx[-1] if numctx and numctx[-1] else '%'+str(len(nums))))
            continue
        c=t[2:]
        if c[0]=='G': k=c[1:]; out+='\x04'+chr(48+num('G'+k.lstrip('R') if c[1]!='R' else c[1:]))
        elif c=='F4': out+='\x0b'
        elif c[0]=='F': out+={'G':'!','H':'?','I':':','K':'%','L':' '}.get(c[1],'')
        elif c[0]=='I':
            f,ty,sl=c[1:]
            if f=='0' and (ty in jpS and ty in '0123' or ty in '01'): out=out[:-1]+'\\eS'+ty if out[-1:]=='\x0b' else out+'\\eS'+ty          # hero / cousin: expanded by the text window
            else: out+='\x03'+f+chr(48+nam(ty+sl))
        elif c[0]=='E':
            op,ty,sl=c[1:]
            if op in OPEN:
                if op=='5':
                    k=(ty+sl) if ty in 'NOPQR' else 'G'+sl
                    out+='\x055'+chr(48+num(k)); numctx.append(k)
                elif op=='0' and ty=='0':
                    if not hero: prob.append('hero gender')
                    out+='\x05M!'; numctx.append(None)
                else: out+='\x05'+OPEN[op]+('@' if op=='K' else chr(48+nam(ty+sl))); numctx.append(None)
                st.append(1)
            elif op in ELIF: out+='\x06\x05'+ELIF[op]+chr(48+nam(ty+sl)); st[-1]+=1
            elif op in ELSE: out+='\x06'
            elif op in END: out+='\x07'*st.pop(); numctx.pop()
        elif c[0] in 'CMRSP': out+=t
        else: prob.append('code '+t)
    if st: prob.append('open test')
    return '\x02!'+out,prob
def lines(s,maxw,w):
    """line breaks as in namefmt.c; w: letter widths for 32 px letters (index = letter - 0x20)"""
    from fontpatch import CODE
    o=list(s); i=0; sp=None; x=at=0.0
    while i<len(s):
        c=s[i]
        if c=='\n': x=0.0; sp=None; i+=1; continue
        if c==' ': sp=i; x+=w[0]; at=x; i+=1; continue
        if s.startswith('\\e',i):
            k=s[i+2]; x+=7*w[65] if k=='S' else (24*float(__import__('os').environ.get('DQH_FSCALE','0.8')) if k=='M' and s[i+3:i+4]=='U' else 32) if k in 'MP' else 0; i+=3 if k=='R' else 4
        else: x+=w[CODE.get(c,ord(c))-32] if c in CODE or ord(c)<128 else 32; i+=1
        if sp is not None and x>maxw+0.5: o[sp]='\n'; x-=at; sp=None
    return ''.join(o)
def render(msg,args,forms,control=None,hero=0):
    """args: names as str, numbers as int (order of the call); control: (name, gender 0/1) of the controlled character; hero: gender of the chosen hero."""
    args=list(args)+[None]*(17-len(args))
    if control: args[16]=control[0]; forms={**forms,control[0].lower():dict(forms.get(control[0].lower()) or dict(plain=control[0],a=control[0],the=control[0],plural=control[0],vowel=0,isplural=0),gender=control[1])}
    assert msg[0]=='\x02'; o=[]; cap=False; act=[True]; i=2
    def put(s):
        nonlocal cap
        k=0
        while k<len(s):
            if s[k:k+2]=='\\e':
                n=3 if s[k+2:k+3]!='R' else 3
                n=3 if s[k+2:k+3]=='R' else 4; o.append(s[k:k+n]); k+=n; continue
            ch=s[k]
            if cap and ch not in ' \n': ch=ch.upper() if ch.isascii() or ch in 'äöüçàâèéêëîïôûùœìòñáíóúøæ' else ch; cap=False
            o.append(ch); k+=1
    def F(a): return forms.get(args[a].lower())
    while i<len(msg):
        c=msg[i]
        if c=='\x05':
            t,a=msg[i+1],ord(msg[i+2])-48; i+=3; v=False
            if act[-1]:
                if a==-15: v={'M':0,'F':1}[t]==hero
                elif t=='5': v=args[a]<2
                else: f=F(a); v=bool(f) and {'H':f['isplural']==1,'8':f['vowel']==1,'M':f['gender']==0,'F':f['gender']==1,'N':f['gender']==2}[t]
            act.append(act[-1] and v); continue
        if c=='\x06': act[-1]=act[-2] and not act[-1]; i+=1; continue
        if c=='\x07': act.pop(); i+=1; continue
        if not act[-1]: i+={'\x03':3,'\x04':2}.get(c,1); continue
        if c=='\x03':
            f=F(ord(msg[i+2])-48); n=args[ord(msg[i+2])-48]; k=msg[i+1]; i+=3
            if f is None or k=='0': put(n)
            else:
                the=f['the']; pre=the[:len(the)-len(f['plain'])]
                put({'1':f['plural'],'6':the,'7':pre+f['plural'],'8':f['a'],'9':'some '+f['plural']}[k])
        elif c=='\x04': put(str(args[ord(msg[i+1])-48])); i+=2
        elif c=='\x0b': cap=True; i+=1
        elif c=='\\' : n=3 if msg[i+2]=='R' else 4; put(msg[i:i+n]); i+=n
        else: put(c); i+=1
    return ''.join(o)
def table_name(name,f,enc_bytes):
    """bytes of a name cell: the name, then the hidden forms (flag byte: 40 | plural | vowel*2 | gender*4)"""
    fl=0x40|(f['isplural']==1)|(f['vowel']==1)<<1|({0:0,1:1,2:2}.get(f['gender'],3))<<2
    return enc_bytes(name)+b'\0\x01'+bytes([fl])+enc_bytes(f['a'])+b'\0'+enc_bytes(f['the'])+b'\0'+enc_bytes(f['plural'])
