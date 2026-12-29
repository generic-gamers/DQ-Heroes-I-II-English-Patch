set -e
cd "$(dirname "$0")"; O=${1:-/tmp/namefmt}; mkdir -p $O
CF="--target=aarch64-none-elf -Oz -ffreestanding -fno-builtin -fno-stack-protector -fno-asynchronous-unwind-tables -fpic -fvisibility=hidden -mcmodel=small -fno-vectorize -fno-slp-vectorize -Wall -I$O"
PS28=$(python3 -c "import os;print(int(float(os.environ.get('DQH_FSCALE','0.8'))>=1))"); CF="$CF -DPS28=$PS28 -DDASH=$(python3 -c "import os;print('%.4ff'%(24*float(os.environ.get('DQH_FSCALE','0.8'))))")"
clang $CF -c namefmt.c -o $O/c.o; clang $CF -c wrap1.c -o $O/w.o; clang --target=aarch64-none-elf -c hook.S -o $O/s.o
ld.lld -T namefmt.ld -e entry2 $O/c.o $O/w.o $O/s.o -o $O/namefmt.elf --no-relax -z max-page-size=16
llvm-objcopy -O binary --only-section=.text $O/namefmt.elf $O/namefmt.bin
llvm-objcopy -O binary --only-section=.wtab $O/namefmt.elf $O/wtab.bin
llvm-readelf -S $O/namefmt.elf | grep -E "got|data|bss" && echo "UNEXPECTED SECTION" && exit 1 || true
llvm-nm $O/namefmt.elf | awk '{print $1,$3}' | grep -E " (entry2|print1|print2|namefmt|meas|rate|build1|meas1|wrap1)$"; stat -c "size %s of 4272" $O/namefmt.bin
