.text
.global entry_meas, entry_builder, entry_draw, build_orig, draw_orig, entry_msg, entry_sub, entry_free, entry_free1, entry_builder1, entry_draw1, build_orig1, game_alloc1
entry_builder:               // replaces the first instruction of 0x8af9dc
    stp x29,x30,[sp,#-0x20]!
    mov x29,sp
    fmov s1,s9                  // 28 Dec 2026: the caller's d9 (hero select: its scale 1 or 0.85, as PS4 0xb3a150); builder (C) keeps x19 itself,
    adrp x5,image0              //   so x19 is no longer saved here (the code keeps its size: entry_builder1 stays at 0x8c10ec)
    add x5,x5,:lo12:image0
    sub x5,x30,x5
    mov x6,x19
    bl builder
    nop
    ldp x29,x30,[sp],#0x20
    ret
build_orig:
    sub sp,sp,#0x1b0
    b builder_2nd
entry_draw:                  // replaces the first instruction of 0x908c3c
    adr x3,draw_orig
    b 1f
entry_draw1:                 // DQH1: replaces the first instruction of 0x1a8494
    adr x3,draw_orig1
1:  ldr w8,[x0,#0x44]
    lsr w8,w8,#24
    cmp w8,#0x51
    b.eq drawmark
    br x3
draw_orig:
    sub sp,sp,#0x80
    b draw_2nd
draw_orig1:
    sub sp,sp,#0x80
    b draw_2nd1
entry_builder1:              // DQH1: replaces the first instruction of 0x158db4
    mov w6,#1
    b core
build_orig1:
    sub sp,sp,#0xd0
    b builder_2nd1
game_alloc1:                 // DQH1 main heap: alloc(heap, align, size, lock)
    stp x29,x30,[sp,#-0x20]!
    str x1,[sp,#0x10]
    bl heap1
    ldr w2,[sp,#0x10]
    mov w1,#16
    mov w3,#1
    ldp x29,x30,[sp],#0x20
    b heap_alloc1
entry_msg:                   // from 0x9a896c: x19 window, [sp+0x30] box size, [sp+0x38] padding, [sp+0x24] lines
    ldr x8,[sp,#0x30]
    ldr s0,[x8]
    ldr x8,[sp,#0x38]
    ldr s1,[x8]
    fadd s1,s1,s1
    fsub s0,s0,s1
    ldr w1,[sp,#0x24]
    mov x0,x19
    bl msgfit
    adrp x8,got_state
    b msg_back
entry_sub:                   // from 0x90b2d8: x20 text, scale pair at [sp+0x18]
    mov x0,x20
    add x1,sp,#0x18
    bl subfit
    mov x20,x0
    fmov s0,wzr
    b sub_back

entry_meas:                  // replaces "bl measure" at the four call sites in msites
    adrp x5,image0
    add x5,x5,:lo12:image0
    sub x5,x30,x5
    b mwrap

entry_free:                  // replaces "bl heap_destroy" when DQH2 is left: its heap and the storage in it are gone
    adrp x8,sv
    add x8,x8,:lo12:sv
    str xzr,[x8]             // sv.pool: gone with the heap
    str wzr,[x8,#12]         // sv.failed
    b heap_destroy
entry_free1:                 // DQH1 is left: replaces "b heap_destroy1" (x0 = heap)
    adrp x8,sv
    add x8,x8,:lo12:sv
    str xzr,[x8]
    str wzr,[x8,#12]
    b heap_destroy1
