# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace the audio samples of an MP4 while keeping everything else of the file (Dub edition).

The Switch movie player is strict about container layout, so the movie is not remuxed: every box, the video samples
and the chunk interleaving stay as they are. Only the audio sample sizes (stsz), the chunk offsets (stco/co64) of both
tracks and the mdat size change. The new track must have the same number of AAC frames per chunk as the old one,
which holds when it has the same frame count (stsc is reused). Pure Python, standard library only (used by the
installer as well as the build)."""
import struct
CONT={b'moov',b'trak',b'mdia',b'minf',b'stbl',b'edts',b'dinf',b'udta'}
def boxes(b,o,e):
    while o<e:
        sz,t=struct.unpack_from('>I4s',b,o); h=8
        if sz==1: sz=struct.unpack_from('>Q',b,o+8)[0]; h=16
        elif sz==0: sz=e-o
        yield t,o,h,sz; o+=sz
def find(b,o,e,path):
    for t,bo,h,sz in boxes(b,o,e):
        if t==path[0]:
            if len(path)==1: yield bo,h,sz
            else: yield from find(b,bo+h,bo+sz,path[1:])
def tracks(moov):
    out=[]
    for to,th,tsz in find(moov,0,len(moov),[b'moov',b'trak']):
        tr={}
        for t,o,h,sz in boxes(moov,to+th,to+tsz): pass
        hd=next(find(moov,to+th,to+tsz,[b'mdia',b'hdlr'])); tr['type']=moov[hd[0]+16:hd[0]+20]
        st=next(find(moov,to+th,to+tsz,[b'mdia',b'minf',b'stbl']))
        for t,o,h,sz in boxes(moov,st[0]+st[1],st[0]+st[2]): tr[t]=(o,sz)
        out.append(tr)
    return out
def table(moov,tr):
    o,_=tr[b'stsz']; ss,n=struct.unpack_from('>II',moov,o+12)
    sizes=list(struct.unpack_from(f'>{n}I',moov,o+20)) if ss==0 else [ss]*n
    if b'stco' in tr: o,_=tr[b'stco']; m=struct.unpack_from('>I',moov,o+12)[0]; co=list(struct.unpack_from(f'>{m}I',moov,o+16)); w=4
    else: o,_=tr[b'co64']; m=struct.unpack_from('>I',moov,o+12)[0]; co=list(struct.unpack_from(f'>{m}Q',moov,o+16)); w=8
    o,_=tr[b'stsc']; k=struct.unpack_from('>I',moov,o+12)[0]; sc=[struct.unpack_from('>III',moov,o+16+12*i) for i in range(k)]
    per=[]
    for i in range(len(co)):
        c=i+1; spc=[s for f,s,_ in sc if f<=c][-1]; per.append(spc)
    return sizes,co,per,w
def read_moov(path, front=True):
    """(offset, bytes) of the moov box. front=True also requires it to come before mdat (as in the Switch movies)."""
    with open(path,'rb') as f:
        f.seek(0,2); n=f.tell(); o=0
        while o+8<=n:
            f.seek(o); hb=f.read(16); sz,t=struct.unpack_from('>I4s',hb,0)
            if sz==1: sz=struct.unpack_from('>Q',hb,8)[0]
            elif sz==0: sz=n-o
            if t==b'moov': f.seek(o); return o,f.read(sz)
            if t==b'mdat' and front: break
            o+=sz
    raise ValueError('moov box not found' if not front else 'moov is not at the start of the file')
def audio_frames(path):
    _,moov=read_moov(path); tr=[t for t in tracks(moov) if t['type']==b'soun']; return len(table(moov,tr[0])[0])
def replace_audio(src, dst, packets, progress=None):
    mo,moov=read_moov(src); moov=bytearray(moov); T=tracks(moov)
    with open(src,'rb') as f:
        f.seek(0,2); flen=f.tell(); f.seek(0); head=f.read(mo)
        # mdat
        p=mo+len(moov); f.seek(p)
        while True:
            hb=f.read(16); sz,t=struct.unpack_from('>I4s',hb,0); h=8
            if sz==1: sz=struct.unpack_from('>Q',hb,8)[0]; h=16
            if t==b'mdat': mdat_o,mdat_h,mdat_sz=p,h,sz; break
            p+=sz; f.seek(p)
        between_start=mo+len(moov)
        f.seek(between_start); between=f.read(mdat_o-between_start)
        chunks=[]
        for ti,tr in enumerate(T):
            sizes,co,per,w=table(moov,tr); k=0
            for ci,(off,n) in enumerate(zip(co,per)):
                chunks.append((off,ti,ci,sum(sizes[k:k+n]),k,n)); k+=n
            tr['tab']=(sizes,co,per,w)
        chunks.sort()
        ai=[i for i,tr in enumerate(T) if tr['type']==b'soun']; assert len(ai)==1,'one audio track expected'; ai=ai[0]
        asz=T[ai]['tab'][0]; assert len(packets)==len(asz),f'audio frame count {len(packets)} != {len(asz)}'
        # new layout
        body_start=mdat_o+16 if mdat_h==16 else mdat_o+8
        newco={i:list(T[i]['tab'][1]) for i in range(len(T))}; pos=body_start; plan=[]
        prev_end=None
        for off,ti,ci,size,k,n in chunks:
            if prev_end is not None and off!=prev_end: gap=(prev_end,off-prev_end)
            else: gap=None
            if gap: plan.append(('gap',gap)); pos+=gap[1]
            elif prev_end is None and off!=body_start: plan.append(('gap',(body_start,off-body_start))); pos+=off-body_start
            newco[ti][ci]=pos
            if ti==ai: data=(k,n); nsize=sum(len(packets[j]) for j in range(k,k+n)); plan.append(('a',data)); pos+=nsize
            else: plan.append(('copy',(off,size))); pos+=size
            prev_end=off+size
        tail=(prev_end,mdat_o+mdat_sz-prev_end)
        if tail[1]>0: plan.append(('gap',tail)); pos+=tail[1]
        new_mdat=pos-mdat_o
        # patch tables
        for i,tr in enumerate(T):
            sizes,co,per,w=tr['tab']
            o,_=tr[b'stco'] if w==4 else tr[b'co64']
            if w==4: assert max(newco[i])<1<<32; struct.pack_into(f'>{len(co)}I',moov,o+16,*newco[i])
            else: struct.pack_into(f'>{len(co)}Q',moov,o+16,*newco[i])
        o,_=T[ai][b'stsz']; ss=struct.unpack_from('>I',moov,o+12)[0]; assert ss==0,'fixed-size audio samples'
        struct.pack_into(f'>{len(packets)}I',moov,o+20,*[len(x) for x in packets])
        with open(dst,'wb') as g:
            g.write(head); g.write(moov); g.write(between)
            if mdat_h==16: g.write(struct.pack('>I4sQ',1,b'mdat',new_mdat))
            else: assert new_mdat<1<<32; g.write(struct.pack('>I4s',new_mdat,b'mdat'))
            done=0
            for kind,a in plan:
                if kind=='a':
                    k,n=a; g.write(b''.join(packets[k:k+n]))
                else:
                    off,size=a; f.seek(off); left=size
                    while left: blk=f.read(min(left,8<<20)); g.write(blk); left-=len(blk)
                    done+=size
                    if progress: progress(done)
            rest=flen-(mdat_o+mdat_sz)
            if rest>0: f.seek(mdat_o+mdat_sz); g.write(f.read(rest))
def write_packets(path,packets):
    with open(path,'wb') as f:
        f.write(b'DQHA'+struct.pack('<I',len(packets))+struct.pack(f'<{len(packets)}I',*[len(p) for p in packets])); f.write(b''.join(packets))
def read_packets(b):
    assert b[:4]==b'DQHA'; n=struct.unpack_from('<I',b,4)[0]; sz=struct.unpack_from(f'<{n}I',b,8); p=8+4*n; out=[]
    for s in sz: out.append(b[p:p+s]); p+=s
    return out
