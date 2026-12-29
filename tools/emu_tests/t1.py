import harness,run_builder as rb,run_measure as rm,wrap_patch as wp
harness.IMG='/home/claude/w/emu/main_v107.bin'
def lines_builder(s,width,patched,size=32.0):
    P=wp.patches() if patched else None
    mu=harness.make(img_path=harness.IMG,patches=P)
    r=rb.run_builder(s,width,size=size,mu=mu)
    if r[0]=='ERR': return r
    n,quads=r
    out={}; qi=0
    for ch in s:
        # quads only for drawn glyphs; spaces dropped when skipped: align by count n
        pass
    return n,quads
def show(s,width,patched,size=32.0):
    P=wp.patches() if patched else None
    mu=harness.make(img_path=harness.IMG,patches=P)
    r=rb.run_builder(s,width,size=size,mu=mu,cap=len(s)+10)
    if r[0]=='ERR': print(r); return
    n,quads=r
    # reconstruct: walk string, assign quads sequentially to non-skipped chars
    lines={}; qi=0
    txt=s
    for q in quads[:n]:
        lines.setdefault(q[1],[]).append(q[0])
    return n,{y:(len(v),round(min(v)),round(max(v))) for y,v in lines.items()}
for s in ('This game features an autosave function. Do not turn off the power while your data is being saved. Autosave uses a single save slot.',):
    for pt in (False,True):
        print(pt,show(s,300.0,pt))

def text_lines(s,width,patched,size=32.0):
    P=wp.patches() if patched else None
    mu=harness.make(img_path=harness.IMG,patches=P)
    r=rb.run_builder(s,width,size=size,mu=mu,cap=len(s)+10)
    n,quads=r
    qi=0; prev_y=None; lines={}
    for ch in s:
        if qi>=n: break
        q=quads[qi]
        if ch==' ' and prev_y is not None and q[1]>prev_y: continue
        lines.setdefault(q[1],'')
        lines[q[1]]+=ch; prev_y=q[1]; qi+=1
    return list(lines.values())
S='This game features an autosave function. Do not turn off the power while your data is being saved. Autosave uses a single save slot.'
for pt in (False,True):
    print(pt)
    for l in text_lines(S,300.0,pt): print('  |'+l+'|')
