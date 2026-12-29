// SPDX-License-Identifier: GPL-3.0-or-later
/* Name entry of both games with the PS4 keyboard (PS4 DQH1 0x2a4150.., DQH2 0xaf6f9f..): four blocks of 6 x 5 keys and the side block (back, OK), ten letters.
   Also: letters with accents in DQH2 text (their own cells in the font, see fontpatch.py). Freestanding; the pieces go into code that is no longer used. */
#pragma GCC visibility push(hidden)
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
#define S(n) __attribute__((section(n)))
#define R1 S(".r1")      /* 0xaa7454: old cursor movement DQH2 */
#define R2 S(".r2")      /* behind r1 */
#define RC S(".rc")      /* tables, with r2 */
#define RP S(".rp")      /* 0xaa7198: DQH2 key pressed */
#define RD S(".rd")      /* 0x2b6f40: rest of the old cursor movement DQH1 */
extern const u8 *const keys1[], *const keys2[];
extern int in1(void), in2(void), press1(int p,int w), rep1(int p,int w), press2(int p,int w), rep2(int p,int w), busy2(void);
extern void snd1(void), snd2(void), del2(u8*o);
extern void *got_net;

/* PS4 0x2a47d0. st = row, column, block. Returns 1 when the cursor moved. */
R1 static int empty(const u8*const*k,int b,int i){ const u8*s=k[b*30+i]; return !*s||*s==' '; }
R1 int kmove(int*st,const u8*const*k,u32 pr,u32 rp){
    int r=st[0],c=st[1],b=st[2],r0=r,c0=c,b0=b,cols=b==4?1:5,cnt=b==4?2:30,rows=(cnt-1)/cols+1; u32 any=pr|rp;
    if(any&0x40){
        if(c==4){ int n=r; do n=(n+1)%rows; while(empty(k,b,n*cols+4)); if(n||pr&0x40) r=n; }
        else if((r+1)*cols+c<cnt) r++; else if(pr&0x40) r=0;
    }else if(pr&0x10||(rp&0x10&&r>0)){
        do r=(r+rows-1)%rows; while(c==4&&empty(k,b,r*cols+4));
    }else if(any&0x20){
        if(b==4){ if(pr&0x20) b=c=0; }
        else if(c<cols-1&&!empty(k,b,r*cols+c+1)) c++;
        else if(r<=(b==3?1:5)){ b++; c=0; }
        else if(pr&0x20) b=c=0;
    }else if(pr&0x80||(rp&0x80&&(b||c))){
        if(c) c--;
        else if(!b&&r<=1) b=4;
        else { b=b?b-1:3; c=4; if(empty(k,b,r*5+4)) c=3; }
    }
    st[0]=r; st[1]=c; st[2]=b; return r!=r0||c!=c0||b!=b0;
}
R1 void move2(u8*o){
    u32 a,b;
    if(*(void**)*(void***)&got_net&&busy2()&0xff) return;
    a=press2(in2(),0); b=rep2(in2(),0);
    if(kmove((int*)(o+0x2364),keys2,a,b)) snd2();
}
RD void move1(u8*o){
    u32 a=press1(in1(),0), b=rep1(in1(),0);
    if(kmove((int*)(o+0x8d44),keys1,a,b)) snd1();
}
/* key pressed: at most ten letters and 18 bytes (the save field holds 20); a further letter replaces the last one, as on the PS4 */
RP int push2(u8*o){
    int*st=(int*)(o+0x2364),*idx=(int*)(o+0x2370); u8*n=o+0x2310; const u8*k; int i,l,m,s;
    if(st[2]>4) return 1;
    if(st[2]==4){
        if(st[0]==1){ if(*idx<1) return 0; o[0x2361]=1; }
        else if(!st[0]) del2(o);
        return 1;
    }
    k=keys2[st[2]*30+st[0]*5+st[1]]; for(m=0;k[m];) m++;
    for(;;){
        for(i=l=s=0;n[i];i++) if((n[i]&0xc0)!=0x80){ l++; s=i; }
        if(l<10&&i+m<=18) break;
        n[s]=0; if(!l) break;
    }
    for(l=0;l<=m;l++) n[i+l]=k[l];
    if(*idx>=9){ st[2]=4; st[0]=1; st[1]=0; } else ++*idx;
    return 1;
}
#include "ext_tab.h"
/* packed UTF-8 code -> cell in the extra font row, or -1 */
R2 int xkey(u32 c){
    int i; u32 h=c>>8;
    if(h==0xc2||h==0xc3||h==0xc5||c>>8==0xe280||c>>8==0xe299) for(i=1;i<64;i++) if(XC[i]==(c&0xffff)) return i;
    return -1;
}
/* the letter at p: advance in PS4 pixels << 2 | bytes; 0 = not in the extra row */
R2 u32 xwid(const u8*p){
    u32 c=p[0]<<8|p[1]; int n=2,k; if(!p[1]) return 0;
    if(p[0]>=0xe0){ if(!p[2]) return 0; c=c<<8|p[2]; n=3; }
    k=xkey(c); return k<0?0:XW[k]<<2|n;
}
