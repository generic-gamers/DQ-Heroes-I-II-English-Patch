SECTIONS { . = 0x14d5c0; .rc : { *(.rc) } . = 0x2b6f40; .rd : { *(.rd) } . = 0xaa7198; .rp : { *(.rp) } . = 0xaa7454; .r1 : { *(.r1) } .r2 : { *(.r2) }
 keys1 = 0x17b67c0; keys2 = 0x180c7c8; in1 = 0x14fb7c; press1 = 0x1505c8; rep1 = 0x1505d8; snd1 = 0xf2d48; in2 = 0x8a2e98; press2 = 0x8a38d0; rep2 = 0x8a38e0; snd2 = 0x84a104;
 busy2 = 0x90be10; got_net = 0x1840a10; del2 = 0xaa7354; glyph_next = 0x907270; gw = 0x253e814;
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.ARM*) } }
