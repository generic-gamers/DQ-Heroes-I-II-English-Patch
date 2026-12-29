import sys,struct,subprocess
sys.path.insert(0,"/mnt/user-data/uploads/DQ Heroes I+II/Patch_v1.22/DQH_English_v1.22_Dub"); import mp4audio
def wav(name):
    b=open(f'/mnt/attach/outputs/DQH_dub_work/movie/{name}.dqha','rb').read(); o=bytearray()
    for p in mp4audio.read_packets(b):
        n=len(p)+7; o+=bytes([0xff,0xf1,(1<<6)|(3<<2)|(2>>2),((2&3)<<6)|(n>>11),(n>>3)&255,((n&7)<<5)|0x1f,0xfc])+p
    return subprocess.run(['ffmpeg','-v','error','-f','aac','-i','-','-ac','1','-ar','16000','-f','s16le','-'],input=bytes(o),stdout=subprocess.PIPE).stdout
if __name__=='__main__':
    w=wav(sys.argv[1]); print(len(w)/32000,'s'); open(f'/tmp/w/dub/{sys.argv[1]}.raw','wb').write(w)
