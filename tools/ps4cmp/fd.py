import sys; sys.path.insert(0,'/tmp/w')
from ids import *
import capstone
img=open('/tmp/w/sub/main_28.bin','rb').read(); W=np.frombuffer(img[:0x580000],'<u4')
C=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def calls(t):
    r=[]
    for i in np.where(((W>>26)==0x25)|((W>>26)==5))[0]:
        o=int(W[i])&0x3ffffff; o=o-0x4000000 if o&0x2000000 else o
        if (int(i)+o)*4==t: r.append(int(i)*4)
    return r
def fstart(a):
    import subprocess; return subprocess.check_output(['python3','/tmp/w/a64.py','f','%x'%a]).decode().split('\n')[0]
