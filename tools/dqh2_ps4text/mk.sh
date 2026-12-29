set -e
CF="--target=aarch64-none-elf -Os -ffreestanding -fno-builtin -fno-stack-protector -fno-asynchronous-unwind-tables -fpic -fvisibility=hidden -mcmodel=small -fno-vectorize -fno-slp-vectorize -Wall"
clang $CF -c port.c -o port.o; clang $CF -c tab.c -o tab.o; clang --target=aarch64-none-elf -c port.S -o ports.o
ld.lld -T port.ld -e entry_builder ports.o port.o tab.o -o port.elf --no-relax -z max-page-size=16
llvm-objcopy -O binary --only-section=.text port.elf port.bin
llvm-readelf -S port.elf | grep -E "got|data|bss" && echo "UNEXPECTED SECTION" || true
llvm-nm port.elf | sort | awk '{print $1,$3}' | grep -E " (entry|build|draw|wrap|msg|sub|sites|noover)" 
