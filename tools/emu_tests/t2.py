import harness,run_builder as rb,run_measure as rm,wrap_patch as wp,t1
harness.IMG='/home/claude/w/emu/main_v107.bin'
import random
random.seed(1)
words='the quick brown fox jumps over lazy dogs and cats while heroes fight monsters in a big castle with magic swords'.split()
bad=0
for trial in range(60):
    s=' '.join(random.choice(words) for _ in range(random.randint(5,30)))
    width=random.choice([160.0,220.0,300.0,400.0])
    mu=harness.make(img_path=harness.IMG,patches=wp.patches())
    # builder lines
    ln=t1.text_lines(s,width,True)
    # measure: x19 params: size, gap
    r=rm.run_measure(s,width,size=32.0,lineh=30.0,patches=wp.patches())
    if r[0]=='ERR': print('ERR',r); bad+=1; continue
    w,h,c=r
    nm=round(h/30)
    # word-split check
    joined=' '.join(ln)
    ok_words=[l for l in ln]
    split=any(False for _ in ln)
    wl=set(s.split()); wb=set(' '.join(ln).split())
    ok = (nm+1==len(ln)) and wl==wb
    if not ok: bad+=1; print('MISMATCH',width,nm,len(ln),s,ln)
print('bad',bad)
