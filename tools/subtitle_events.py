# SPDX-License-Identifier: GPL-3.0-or-later
"""Adds the PS4 cutscene subtitle lines that have no row of their own in the Switch tables (v1.23).

Subtitle row N (DQH1 entry 101, DQH2 entry 917) is shown at the time in record N of the timing table:
  DQH1 entry 58, sub-table 47 (1,750 records); DQH2 entry 122 (2,000 records, 1,982 used).
  Record, 12 bytes: i32 start, i32 end (1/60 s from the start of the movie), u16 movie, u8 hero (0 male, 1 female, 255 both), u8.
PS4 English tables, same format: DQH1 entry 6236 (1,765), DQH2 entry 7105 (2,010).

Both tables keep their size. A row that only repeats the line before it (one PS4 sentence over two Japanese rows) is merged into that
line, whose display time is extended, as on the PS4; the freed row is moved to where the new line belongs. The rows between move by one
place together with their times. The order matters: DQH1 0x1aad88 only moves forward through a movie's rows.
Placement list: translation/ps4_subtitle_events_v123.json."""
import struct
GAMES={'/dqh1/':dict(text=101,timing=58,sub=47,movies=0x45),'/dqh2/':dict(text=917,timing=122,sub=0,movies=0x31)}
MAXGAP=90      # rows further apart than 1.5 s are not merged

def sub_range(d,sub):
    n=struct.unpack_from('<I',d)[0]; A=struct.unpack_from(f'<{2*n}I',d,4)
    if n==1: return A[0],A[1]
    # DQH1: offsets first or (offset,size) pairs
    o,s=A[2*sub],A[2*sub+1]
    if A[0]+A[1]<=A[2] and A[2]-A[0]-A[1]<0x100: return o,s
    return A[sub],A[n+sub]

def recs(d,g):
    o,s=sub_range(d,GAMES[g]['sub']); return [list(struct.unpack_from('<iiHBB',d,o+12*i)) for i in range(s//12)]

def put(d,g,R):
    o,s=sub_range(d,GAMES[g]['sub']); assert len(R)*12==s
    return d[:o]+b''.join(struct.pack('<iiHBB',*r) for r in R)+d[o+s:]

def relayout(g,texts,R,events,encode):
    """texts: list of bytes per row, R: records. Returns (texts, records, log)."""
    n=len(texts); row=[dict(id=i,t=texts[i],r=list(R[i])) for i in range(min(n,len(R)))]
    by={x['id']:x for x in row}; log=[]
    used=lambda x: x['r'][2]<=GAMES[g]['movies'] and x['r'][1]>x['r'][0]
    keep=set()
    for ev in events:
        for i,s,e in ev.get('times',[]): by[i]['r'][0:2]=[s,e]; keep.add(i)
        for i,f in ev.get('hero',[]): by[i]['r'][2+1:]=[f,0]; keep.add(i)
        keep|={ev.get('after'),ev.get('before')}
    new=[]
    for ev in events:
        a=by[ev['after'] if 'after' in ev else ev['before']]; f=ev['flag']
        new.append((ev,a,dict(id='P%d'%ev['ps4'],t=encode(ev['text']),r=[ev['start'],ev['end'],a['r'][2],f,(a['r'][4] if f==255 else 0)])))
    def donors():
        o=[]
        for x,y in zip(row,row[1:]):
            if y['id'] in keep or x['id'] is None or not used(x) or not used(y): continue
            if y['t'] and x['t']==y['t'] and x['r'][2:]==y['r'][2:] and 0<=y['r'][0]-x['r'][1]<=MAXGAP: o.append((x,y))
        return o
    for ev,a,x in new:
        D=donors(); assert D,'no free row'
        pa=row.index(a); p,y=min(D,key=lambda z:(z[0]['r'][2]!=a['r'][2],abs(row.index(z[1])-pa)))
        p['r'][1]=y['r'][1]; row.remove(y); k=row.index(a)+(1 if 'after' in ev else 0); row.insert(k,x)
        log.append((ev,y['id'],p['id']))
    out=[x['t'] for x in row]+list(texts[len(row):]); rr=[x['r'] for x in row]+[list(r) for r in R[len(row):]]
    assert len(out)==n and len(rr)==len(R)
    return out,rr,log,[x['id'] for x in row]

def dub_table(g,R,order,EN,events,encode):
    """Dub edition: the PS4 English subtitles exactly as the PS4 shows them (translation/ps4_subtitle_times_en_v123.json).
    R: records after relayout; order: row ids from relayout. The PS4 shows a sentence whole for its whole time and leaves the second
    of two Japanese rows empty; the Undub shows such a sentence in two halves because the Japanese voice speaks it in two parts.
    A line without a PS4 time is never shown there: (-1,-1). Returns (texts, records, log)."""
    tx=[]; out=[list(r) for r in R]; log=[]; last={}; EV={str(v['ps4']):v['text'] for v in events}
    for i,k in enumerate(order):
        if isinstance(k,str): (s,e),kind,x=EN['lines'][k[1:]],'line',EV[k[1:]]
        elif str(k) in EN['rows']: x,s,e,kind=EN['rows'][str(k)]; x=EN['text'].get(str(x),'')
        else: tx.append(b''); continue                      # DQH1 row 1036: unused in the game's own table
        f=out[i][2:4]; prev=max((last[q] for q in ((f[0],255),tuple(f)) if q in last),default=None)      # line before it for the same hero
        tx.append(encode(x) if kind=='line' else b'')
        if e<=s or (g=='/dqh1/' and kind=='empty'):
            if kind=='line': log.append((i,x))
            # DQH1 only moves forward: an empty row that matches first makes the game skip real lines, so it gets the time of the line before it
            s,e=out[prev][:2] if g=='/dqh1/' and prev is not None else (-1,-1)
        out[i][0:2]=[s,e]
        if kind=='line': last[tuple(f)]=i
    return tx,out,log
