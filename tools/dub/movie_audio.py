# SPDX-License-Identifier: GPL-3.0-or-later
"""Dub edition: English audio for the story movies.

The PS4 story movies have two AAC tracks, Japanese first and English second (DQH1 stereo, DQH2 5.1); the Switch
movies have one stereo Japanese track and the same picture. Some Switch movies start a few frames later than the
PS4 ones (DQH1 mv004: 0.200 s), so the offset is measured by cross-correlating the Switch track with the PS4
Japanese track. The English track is cut at that offset, mixed to stereo with the matrix that turns the PS4
Japanese track into the Switch one (least squares, DQH2 5.1 only), and encoded to AAC-LC 48 kHz stereo with exactly
as many frames as the Switch track, so the frames can be swapped into the Switch file (mp4audio.py)."""
import subprocess, numpy as np, struct
import json
def read_aud(path):
    """.aud file written by dub_extract.py -> (info, [(asc_hex, [packets])...], head bytes)"""
    b=open(path,'rb').read(); assert b[:4]==b'DQHX'; n=struct.unpack_from('<I',b,4)[0]; info=json.loads(b[8:8+n])
    p=8+n; head=b[p:p+info['head']]; p+=info['head']; T=[]
    for t in info['tracks']:
        pk=[]
        for s in t['sizes']: pk.append(b[p:p+s]); p+=s
        T.append((t['asc'],pk))
    return info,T,head
def adts(asc_hex, packets):
    a=bytes.fromhex(asc_hex); aot=a[0]>>3; sfi=((a[0]&7)<<1)|(a[1]>>7); ch=(a[1]>>3)&15; out=bytearray()
    for p in packets:
        L=len(p)+7
        out+=bytes([0xFF,0xF1,((aot-1)<<6)|(sfi<<2)|(ch>>2),((ch&3)<<6)|(L>>11),(L>>3)&0xFF,((L&7)<<5)|0x1F,0xFC])+p
    return bytes(out), ch
def pcm(track, rate=48000):
    data,ch=adts(*track)
    r=subprocess.run(['ffmpeg','-v','error','-f','aac','-i','pipe:0','-ac',str(ch),'-ar',str(rate),'-f','f32le','pipe:1'],
                     input=data,capture_output=True,check=True).stdout
    return np.frombuffer(r,'<f4').reshape(-1,ch)
def lag(a, b):
    """samples by which b (PS4) leads a (Switch): a[t] ~ b[t+lag]"""
    from numpy.fft import rfft, irfft
    n=1<<int(np.ceil(np.log2(len(a)+len(b))))
    c=irfft(rfft(a,n)*np.conj(rfft(b,n)),n); k=int(np.argmax(c)); l=k if k<n//2 else k-n
    return -l, float(c[k]/np.sqrt((a**2).sum()*(b**2).sum()))
def adts_frames(b):
    out=[]; p=0
    while p+7<=len(b):
        assert b[p]==0xFF and b[p+1]&0xF0==0xF0, 'ADTS sync'
        prot=b[p+1]&1; fl=((b[p+3]&3)<<11)|(b[p+4]<<3)|(b[p+5]>>5); h=7 if prot else 9
        out.append(b[p+h:p+fl]); p+=fl
    return out
def build(switch_aud, ps4_aud, jp=0, en=1, bitrate='256k'):
    """-> (packets, info). switch_aud / ps4_aud: .aud files from dub_extract.py"""
    _,ST,_=read_aud(switch_aud); _,PT,_=read_aud(ps4_aud)
    nframes=len(ST[0][1]); sw=pcm(ST[0]); pj=pcm(PT[jp]); pe=pcm(PT[en]); chs=pj.shape[1]
    assert sw.shape[1]==2
    # offset at 8 kHz mono, then refined at 48 kHz around it
    d=6; a=sw.mean(1)[::d]; b=pj.mean(1)[::d]; L0,_=lag(a,b); L0*=d
    best=None
    for L in range(L0-d,L0+d+1):
        n=min(len(sw),len(pj)-max(L,0))-abs(min(L,0))
        x=sw[max(-L,0):max(-L,0)+n].mean(1); y=pj[max(L,0):max(L,0)+n].mean(1)
        c=float(np.dot(x,y)/np.sqrt(np.dot(x,x)*np.dot(y,y)))
        if best is None or abs(c)>abs(best[1]): best=(L,c)
    L,corr=best
    # stereo mix: least squares Switch(L,R) ~ PS4 JP channels, applied to the English track
    n=min(len(sw), len(pj)-L) if L>=0 else min(len(sw)+L,len(pj))
    if chs==2: M=np.eye(2)
    else:
        X=pj[max(L,0):max(L,0)+n]; Y=sw[max(-L,0):max(-L,0)+n]; M,_,_,_=np.linalg.lstsq(X,Y,rcond=None)
    E=pe@M
    tgt=np.zeros((nframes*1024,2),np.float32)
    src=E[max(L,0):]; dst0=max(-L,0); k=min(len(src),len(tgt)-dst0); tgt[dst0:dst0+k]=src[:k]
    # the AAC encoder delays its output by 1024 samples; the Switch edit list starts at media time 0
    inp=tgt[1024:]
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','aac','-b:a',bitrate,'-f','adts','pipe:1'],
                     input=np.clip(inp,-1,1).astype('<f4').tobytes(),capture_output=True,check=True).stdout
    fr=adts_frames(r)
    assert len(fr)>=nframes, (len(fr),nframes)
    return fr[:nframes], dict(offset=L, corr=round(corr,4), matrix=np.round(M,3).tolist())
