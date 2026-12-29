# SPDX-License-Identifier: GPL-3.0-or-later
"""Program changes for the PS4 name forms: list of (address, original bytes or None, new bytes). Used by dqh2_ps4text/build17.py."""
import subprocess,struct,keystone
ks=keystone.Ks(keystone.KS_ARCH_ARM64,keystone.KS_MODE_LITTLE_ENDIAN)
asm=lambda s,a: bytes(ks.asm(s,a)[0])
def records(folder):
    nb=open(folder+'/namefmt.bin','rb').read(); assert len(nb)<=0x152f2c-0x151e7c,'does not fit'
    S={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output(['llvm-nm',folder+'/namefmt.elf']).decode().splitlines()}
    R=[(0x151e7c,None,nb),                                                                      # private helpers of DQH1's print function, no longer used
       (0x14d3d0,asm('sub sp,sp,#0x70',0),asm(f'b #{S["print1"]}',0x14d3d0)),                   # DQH1 print function -> DQH2's copy
       (0x8a4c4c,asm('sub sp,sp,#0x70',0),asm(f'b #{S["entry2"]}',0x8a4c4c)),                   # DQH2 print function
       (0x9a8650,asm('mov x1,x22',0),asm(f'bl #{S["meas"]}',0x9a8650)),                         # battle notice: measure the filled-in text
       (0x1db2a8,asm('bl #0x33640',0x1db2a8),asm(f'bl #{S["rate"]}',0x1db2a8)),                 # DQH1 completion rate: number inside the label
       (0x1db30c,asm('fadd s0,s8,s0',0),asm('fmul s0,s0,s0',0)),                                # ... and the separate number off screen (268 x 268)
       (0x1041db8+4*7,struct.pack('<i',0xa7f7e4-0x1041db8),struct.pack('<i',0xa7f804-0x1041db8))]  # DQH2 message 442: person and vocation, like message 436
    R+=[(0x158db4,None,asm(f'b #{S["build1"]}',0x158db4)),                                       # DQH1 text builder: wrap at the PS4 widths, then on to the extra letter storage (dqh2_ps4text)
        (0x15dcb8,asm('sub sp,sp,#0x90',0),asm(f'b #{S["meas1"]}',0x15dcb8))]                    # DQH1 text measuring: the same
    wt=open(folder+'/wtab.bin','rb').read(); assert len(wt)<=0x14d5c0-0x14d3d8; R.append((0x14d3d8,None,wt))     # PS4 widths (wrap1.c), in the old body of DQH1's print function (its first instruction jumps away)
    return R
