SECTIONS { . = 0x8c1088; .text : { *(.text*) *(.rodata*) } 
 image0 = 0; sv = 0x253e800; vt_d2 = 0x1808308; vt_d1 = 0x17b39f0; draw_2nd1 = 0x1a8498; builder_2nd1 = 0x158db8; heap1 = 0x14f504; heap_alloc1 = 0x14f284; heap_destroy1 = 0x14f6c8; got_state = 0x183a008;
 game_alloc = 0xadf800; heap_destroy = 0xadf780; measure = 0x8b5e4c; builder_2nd = 0x8af9e0; draw_2nd = 0x908c40; msg_back = 0x9a8970; sub_back = 0x90b2dc;
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.ARM*) } }
