SECTIONS { . = 0x151e7c; .text : { *(.text*) *(.rodata*) }
 . = 0x14d3d8; .wtab : { *(.wtab) }
 tab1 = 0x183d700; tab2 = 0x183ed58; buf = 0x253e820; charname = 0x6ed584; state = 0x183a008; party = 0x18372f8; units = 0x183e980; gettext1 = 0x33640; sprintf1 = 0x14d98c;
 wtab = 0x183c218; getrow = 0x7b956c; print2_rest = 0x8a4c50; image0 = 0; build1_next = 0x8c10ec; meas1_rest = 0x15dcbc;
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.ARM*) } }
