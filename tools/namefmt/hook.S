.text
.global print2
print2:                      // DQH2 0x8a4c4c, original code (its first instruction was replaced by the hook)
    sub sp,sp,#0x70
    b print2_rest
.global entry2
entry2:                      // replaces the first instruction of 0x8a4c4c
    cbz x2,print2
    ldrb w9,[x2]
    cmp w9,#2
    b.ne print2
    mov w4,#2
    b namefmt

.global meas
meas:                        // DQH2 0x9a8650: a battle notice is measured before it is filled in; x22 = text, result in x1
    mov x1,x22
    ldrb w9,[x22]
    cmp w9,#2
    b.ne 1f
    stp x29,x30,[sp,#-0x40]!
    stp x0,x2,[sp,#0x10]
    stp x3,x4,[sp,#0x20]
    stp s0,s1,[sp,#0x30]
    adrp x0,buf
    add x0,x0,:lo12:buf
    mov w1,#0x200
    mov x2,x22
    mov x3,xzr
    mov w4,#2
    bl namefmt
    adrp x1,buf
    add x1,x1,:lo12:buf
    ldp s0,s1,[sp,#0x30]
    ldp x3,x4,[sp,#0x20]
    ldp x0,x2,[sp,#0x10]
    ldp x29,x30,[sp],#0x40
1:  ret
.global rate
rate:                        // DQH1 0x1db2a8, replaces "bl gettext" for the label "%d%% completed"; w20 = rate
    stp x29,x30,[sp,#-0x10]!
    bl gettext1
    mov x2,x0
    cmp w20,#0
    csel w3,wzr,w20,lt
    mov w8,#0x64
    cmp w3,#0x64
    csel w3,w8,w3,gt
    adrp x0,buf
    add x0,x0,:lo12:buf
    mov w1,#0x40
    bl sprintf1
    adrp x0,buf
    add x0,x0,:lo12:buf
    ldp x29,x30,[sp],#0x10
    ret

.global build1
build1:                      // DQH1 0x158db4, text builder: x2 = text, letter size at x0+0x10
    stp x29,x30,[sp,#-0x50]!
    stp x0,x1,[sp,#0x10]
    stp x2,x3,[sp,#0x20]
    stp x4,x5,[sp,#0x30]
    stp s0,s1,[sp,#0x40]
    ldr s0,[x0,#0x10]
    mov x0,x2
    adrp x1,image0
    sub x1,x30,x1
    add x2,sp,#0x50
    add x3,sp,#0x40
    mov x4,x19
    mov x5,x20
    mov x6,x25
    bl wrap1
    mov x9,x0
    ldp s0,s1,[sp,#0x40]
    ldp x4,x5,[sp,#0x30]
    ldp x2,x3,[sp,#0x20]
    ldp x0,x1,[sp,#0x10]
    ldp x29,x30,[sp],#0x50
    mov x2,x9
    b build1_next
.global meas1
meas1:                       // DQH1 0x15dcb8, text measuring: x1 = text, letter size at x2
    stp x29,x30,[sp,#-0x60]!
    stp x0,x1,[sp,#0x10]
    stp x2,x3,[sp,#0x20]
    stp x4,x5,[sp,#0x30]
    str x6,[sp,#0x40]
    stp s0,s1,[sp,#0x50]
    ldr s0,[x2]
    mov x0,x1
    adrp x1,image0
    sub x1,x30,x1
    add x2,sp,#0x60
    mov x3,xzr
    mov x4,x19
    bl wrap1
    mov x9,x0
    ldp s0,s1,[sp,#0x50]
    ldr x6,[sp,#0x40]
    ldp x4,x5,[sp,#0x30]
    ldp x2,x3,[sp,#0x20]
    ldp x0,x1,[sp,#0x10]
    ldp x29,x30,[sp],#0x60
    mov x1,x9
    sub sp,sp,#0x90
    b meas1_rest
