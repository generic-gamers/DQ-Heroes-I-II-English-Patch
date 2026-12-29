set -e
cd "$(dirname "$0")"; O=${1:-/tmp/kb}; mkdir -p $O
CF="--target=aarch64-none-elf -Os -ffreestanding -fno-builtin -fno-stack-protector -fno-asynchronous-unwind-tables -fpic -fvisibility=hidden -mcmodel=small -fno-vectorize -fno-slp-vectorize -Wall"
FB=$(python3 -c "import struct,os;b=struct.unpack('<I',struct.pack('<f',36/32*float(os.environ.get('DQH_FSCALE','0.8'))))[0];print('-DKBF_LO=%d -DKBF_HI=%d'%(b&0xffff,b>>16))")
clang $CF -c kb.c -o $O/c.o; clang --target=aarch64-none-elf $FB -c kb.S -o $O/s.o
ld.lld -T kb.ld -e move2 $O/c.o $O/s.o -o $O/kb.elf --no-relax -z max-page-size=16
for s in r1 r2 rp rd rc; do llvm-objcopy -O binary --only-section=.$s $O/kb.elf $O/$s.bin; done
llvm-readelf -SW $O/kb.elf | grep -E " \.(got|data|bss|rodata)" && echo "UNEXPECTED SECTION" || true
wc -c $O/r?.bin
