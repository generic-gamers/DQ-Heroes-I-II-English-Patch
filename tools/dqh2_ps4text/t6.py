# rows redrawn every frame must not push out a heading that is not drawn yet (Camera Settings)
from emu import *; from t2 import und
e=Emu(build17.final()); e.setup(); H=0x31314000; e.quads(H,8)
e.call(0x8af9dc,[STATE,H,e.text('Camera Settings'),8,0],lr=RET)
rows=[0x31318000+0x200*i for i in range(40)]
for r in rows: e.quads(r,4)
for f in range(30):
    for r in rows: e.call(0x8af9dc,[STATE,r,e.text('Row number text'),4,0],lr=RET)
print('heading after 1200 redraws:',und(letters(e,e.draw(H,8)))); print('row:',und(letters(e,e.draw(rows[7],4))))
