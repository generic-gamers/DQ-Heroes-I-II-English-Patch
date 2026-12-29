import harness,run_builder as rb,run_measure as rm,wrap_patch as wp,t1
harness.IMG='/home/claude/w/emu/main_upd.bin' if False else '/home/claude/w/emu/main_v107.bin'
def quads(s,width,pt):
    mu=harness.make(patches=wp.patches() if pt else None)
    return rb.run_builder(s,width,mu=mu,cap=len(s)+10)
def meas(s,width,pt): return rm.run_measure(s,width,lineh=30.0,patches=wp.patches() if pt else None)
jp=['これはテストです。ゆうしゃはまものをたおした。\nつぎのへやへすすめ','アクト　は　ホミロンに　はなしかけた！ＡＢＣ１２３','\x1bS1は　おどろいた！']
for s in jp:
    for w in (150.0,300.0):
        a=quads(s,w,False); b=quads(s,w,True); print('JP builder same:',a==b, 'measure same:',meas(s,w,False)==meas(s,w,True))
# ascii with hard newlines and escapes
for s in ('Hello there,\nbrave hero! Welcome\nto the castle of Alefgard.','\x1bS1 found a very long potion of strength-enhancement!','Supercalifragilisticexpialidocious is long','  leading spaces and trailing   '):
    for w in (150.0,300.0):
        print(repr(s[:30]),w,t1.text_lines(s.replace('\x1bS1','\x1bS1'),w,True) if '\x1b' not in s else '(esc)', meas(s,w,True))
