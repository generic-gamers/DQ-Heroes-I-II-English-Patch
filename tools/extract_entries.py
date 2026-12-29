# SPDX-License-Identifier: GPL-3.0-or-later
"""Step 0: read the LINKDATA entries the patch changes from your extracted RomFS into work/cache/entries.pkl."""
import json, struct, pickle, os
from config import *
import ld
need=json.load(open(os.path.join(TOOLS,'entries_needed.json')))
SUB={'/dqh1/':'dqh1','/dqh2/':'dqh2','/':''}
out={}
for pre,es in need.items():
    d=os.path.join(ROMFS,SUB[pre])
    b=open(os.path.join(d,'LINKDATA.IDX'),'rb').read()
    E=[struct.unpack_from('<QQQQ',b,i) for i in range(0,len(b),32)]
    out[pre]={'idx':E}
    with open(os.path.join(d,'LINKDATA.BIN'),'rb') as f:
        for e in es:
            off,size,cs,comp=E[e]
            if size==0: continue
            f.seek(off); raw=f.read(cs if comp else size)
            out[pre][e]=ld.kt_decompress(raw) if comp else raw
    print(pre,len(es),'entries')
pickle.dump(out,open(CACHE,'wb'))
