from rl import *
L=[(0x178850,44),(0x178994,44),(0x178890,88),(0x178a58,88),(0x17dc70,44),(0x17dda0,44),(0x17dccc,88),(0x17de5c,88),(0x1b1360,44),(0x1b13c0,88),(0x1b1420,132),(0x1bb4dc,44),(0x1bb520,88),(0x1bb630,44),(0x1bb6f4,88),
(0x1bdc18,44),(0x1bdc5c,88),(0x1bdd6c,44),(0x1bde30,88),(0x1e6954,44),(0x1e6998,88),(0x1e6aa8,44),(0x1e6b6c,88),(0x1fa2fc,44),(0x1fa380,88),(0x1fa488,44),(0x1fa57c,88),(0x2969c4,36),(0x296a20,72),(0x296aec,36),(0x296b90,72)]
loc={}
for v in(44.,88.,132.,36.,72.):
    p=struct.pack('<f',v); loc[v]=[k for k in range(0x1002000,0x1016000,4) if img[k:k+4]==p]
print({k:[hex(x) for x in v[:6]] for k,v in loc.items()})
for a,v in L:
    i=next(C.disasm(img[a:a+4],a)); m=re.match(r'(s\d+), \[(x\d+), #(0x[0-9a-f]+)\]',i.op_str); r=m.group(2)
    b=a-4
    while True:
        j=next(C.disasm(img[b:b+4],b))
        if j.mnemonic=='adrp' and j.op_str.startswith(r+','): break
        b-=4
    page=int(j.op_str.split('#')[1],16); cur=f(page+int(m.group(3),16))
    # other uses of the register between adrp and its next definition
    use=[]; c=b+4
    for _ in range(400):
        q=next(C.disasm(img[c:c+4],c)); w=re.findall(r'\b[xw]%s\b'%r[1:],q.op_str)
        if w and c!=a:
            d=q.op_str.split(', ')[0]
            if q.mnemonic in('adrp','mov','ldr','ldrb','ldp','ldur','movz') and d[1:]==r[1:] and len(w)==1: break
            use.append((hex(c),q.mnemonic,q.op_str)); 
            if len(use)>1: break
        if q.mnemonic=='ret': break
        c+=4
    same=[x for x in loc[float(v)] if x&~0xfff==page]
    print(hex(a),i.op_str,'adrp',hex(b),'cur',cur,'->',v,'same page' if same else 'CHANGE PAGE','other uses',use)
