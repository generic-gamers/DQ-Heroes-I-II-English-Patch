#pragma GCC visibility push(hidden)
/* DQH2 (Switch 1.0.3): PS4-style text engine additions. Freestanding, linked at a fixed image address (position independent code).
   Lives in the body of 0x8c1080, a duplicate of the glyph builder that now forwards to the main one. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;
typedef struct { u64 vt; u32 flags; u32 pad; u64 tex; float uv[4]; float x,y,x2,y2,z; u32 c1,c2; u32 mark; } Quad;   /* 0x48 */
_Static_assert(sizeof(Quad)==0x48,"quad");
#define NQ1 40            /* extra letters: 96 short texts ... */
#define NE1 96
#define NQ2 256           /* ... and 16 long ones alive at the same time */
#define NE2 16
#define NE (NE1+NE2)
#define NS 480            /* scratch */
#define ISMARK(m) (((m)>>24)==0x51)      /* mark = 0x51 | serial (17 bits) | entry (7 bits) */
typedef struct { float uv[4]; float x,y; u32 n; u32 stamp; u32 mark; float x2,y2; u32 tex; Quad *own; u64 pad; Quad q[]; } Entry;
_Static_assert(sizeof(Entry)==0x40,"entry");
#define NK 124            /* letters of the DQH2 name entry keyboard */
typedef struct { Quad k[NK]; u8 a[NE1][0x40+NQ1*0x48]; u8 b[NE2][0x40+NQ2*0x48]; Quad s[NS]; } Pool;
#define ENT(p,i) ((Entry*)((i)<NE1?(p)->a[i]:(p)->b[(i)-NE1]))
typedef struct { Pool *pool; u32 tick; u32 failed; u32 serial; u32 pad; u64 pad2; char buf[0x500]; u8 save[0x190]; } SV;
extern SV sv;                                     /* 0x253e800, unused tail of .bss */
extern u8 vt_d2,vt_d1;                            /* vtables of the letter quads: DQH2, DQH1 */
extern void *got_state;                           /* GOT slot -> pointer to the text state */
extern void *game_alloc(int align,unsigned size);
extern int  measure(void*st,const char*s,const float*scale,float*out,int w4,float spc,float w);
extern int  build_orig(void*st,Quad*a,const char*s,int cap,int w4,float maxw);
/* the same for DQH1 (its own copy of the text engine: same call, same quads, other addresses) */
extern int  build_orig1(void*st,Quad*a,const char*s,int cap,int w4,float maxw);
extern void *game_alloc1(int align,unsigned size);
typedef Quad*Draw(Quad*q,void*ctx,void*list);
#define F(st,o) (*(float*)((u8*)(st)+(o)))
#define ST 0x27e00
static inline void cpy(void*d,const void*s,unsigned n){ volatile u32*a=d; const u32*b=s; for(n>>=2;n--;)*a++=*b++; }

/* ---- PS4 wrap: width table per draw call (return address), taken from the PS4 executable ---- */
typedef u32 Site;   /* packed as in tab.c */
#define SKEY(ra) (((ra)-0x800000u)>>2)
#define SW(v) ((float)(((v)>>3&0x1ff)*2))
#define SL(v) ((int)((v)&7))
extern const Site sites[]; 
#define IMG(p) ((u32)((u64)(p)-(u64)&image0))
extern u8 image0;

static float wid(void*st,const float*sc,char*s,char*e){ char k=*e; float o[2]; *e=0; measure(st,s,sc,o,0,0,0); *e=k; return *s&&s!=e?o[0]:0; }
/* returns the horizontal scale (1 = unchanged). s is edited in place; its length never changes. */
float wrapfit(void*st,char*s,const float*sc,float W,int L){
    float M=0,l=0,sp,r=1; int n=1; char*p,*q,*b;
    static const char space[4]=" "; float o[2]; measure(st,space,sc,o,0,0,0); sp=o[0];
    for(p=s;;p=q+1){ for(q=p;*q&&*q!='\n';q++){ if(*q==0x1b&&q[1]){q++; if(*q!='R'&&q[1]) q++;} }
        b=q; while(b>p&&b[-1]==' ') b--; l=wid(st,sc,p,b); if(l>M)M=l; if(!*q)break; n++; }
    if(M<=W+1&&(L<=0||n<=L)) return 1;
    /* as on the PS4 every break in the text is a real break (mark 1); only the breaks set below are added */
    for(p=s;*p;p++){ if(*p==0x1b&&p[1]){p++; if(*p!='R'&&p[1]) p++;} else if(*p=='\n')*p=1; }
    for(;;){
        float lim=(W+1)/r,x=0; char*last=0; n=1;
        for(p=s;*p;){ q=p; while(*q&&*q!=' '&&*q!='\n'&&*q!=1){ if(*q==0x1b&&q[1]){q++; if(*q!='R'&&q[1]) q++;} q++; }
            l=wid(st,sc,p,q);
            if(last&&q!=p&&x+l>lim){ *last='\n'; n++; x=0; }
            x+=l; if(!*q)break;
            if(*q==1){ n++; x=0; last=0; } else { *q=' '; last=q; x+=sp; }
            p=q+1; }
        if(L<=0||n<=L) break;
        r-=0.025f; if(r<0.5f){ float t=(float)L/(float)n; if(t<r) r=t; }
        if(r<0.2f) break;
    }
    for(p=s;*p;p++) if(*p==1)*p='\n';
    return r;
}

/* dialogue window: called right after the text was copied into its buffer */
void msgfit(u8*obj,float W,int L){
    float*sc=(float*)(obj+0x7c);
    if(W<=0) return;
    sc[0]*=wrapfit(*(void**)got_state,(char*)obj+0x8a,sc,W,L);
}
/* cutscene subtitles: PS4 wraps at 85% of the screen */
const char*subfit(const char*s,const float*sc){
    int i; for(i=0;i<0x4fc&&s[i];i++) sv.buf[i]=s[i]; sv.buf[i]=0;
    if(s[i]) return s;
    wrapfit(*(void**)got_state,sv.buf,sc,1632.0f,0); return sv.buf;
}

/* windows that measure their text before drawing it: measure the wrapped text */
extern const Site msites[];
int mwrap(void*st,const char*s,const float*sc,float*o,int w4,float spc,float w,u32 ra){
    const Site*t; int i;
    for(t=msites;*t;t++) if(*t>>12==SKEY(ra)){
        for(i=0;i<0x4fc&&s[i];i++) sv.buf[i]=s[i]; sv.buf[i]=0;
        if(!s[i]){ wrapfit(st,sv.buf,sc,SW(*t),SL(*t)); s=sv.buf; } break; }
    return measure(st,s,sc,o,w4,spc,w);
}

static int bound(const char*s,int cap,int d1){ int n=0; for(;*s;s++){ if(!d1&&(*s&0xc0)==0x80)continue; n+= *s==0x1b?12:1; if(n>NS)break; } return n; }
extern const u32 noover[];

static Pool*getpool(int d1){
    int i; if(!sv.pool&&!sv.failed){ Pool*p=d1?game_alloc1(16,sizeof(Pool)):game_alloc(16,sizeof(Pool)); if(p){
        for(i=0;i<NE;i++){ Entry*E=ENT(p,i); E->stamp=0; E->n=0; E->mark=0; }
        for(i=0;i<NK;i++){ p->k[i].vt=(u64)&vt_d2; p->k[i].flags=0x80300980; p->k[i].mark=0; p->k[i].tex=0; }
        sv.pool=p; } else sv.failed=1; }
    return sv.pool; }
void*kbpool(void){ return getpool(0); }
static void drop(int k){ Entry*E=ENT(sv.pool,k); E->mark=0; E->stamp=0; }

/* letters beyond the capacity of the array go to the pool. d1: called from DQH1 */
int core(void*st,Quad*a,const char*s,int cap,int w4,float maxw,u32 ra,int d1){
    int n,m,i,own=-1; Entry*E; int(*orig)(void*,Quad*,const char*,int,int,float)=d1?build_orig1:build_orig; u8*sb=(u8*)st+(d1?0:0x27e40);
    if(!a||!s||cap<=0) goto plain;
    /* a text that is set again keeps its own storage, and that stays valid the whole time: the game may draw the text while it is
       being rebuilt, and a copied window (same mark, other address) must not take the original's letters away */
    for(i=0;i<cap;i++) if(ISMARK(a[i].mark)){ u32 k=a[i].mark&0x7f;
        if(i==cap-1&&sv.pool&&k<NE&&ENT(sv.pool,k)->mark==a[i].mark&&ENT(sv.pool,k)->own==a) own=k; else a[i].mark=0; }
    if(cap>1&&cap<NS&&bound(s,cap,d1)>cap&&a[0].vt==(u64)(d1?&vt_d1:&vt_d2)&&(d1||ra!=noover[0])){
        if(getpool(d1)){
            Quad*S=sv.pool->s,*T=&a[cap-1]; int b,hi,mx;
            m=bound(s,cap,d1)+1; if(m>NS)m=NS;
            for(i=0;i<m;i++){ S[i].vt=a[0].vt; S[i].flags=a[0].flags; S[i].mark=0; S[i].tex=a[0].tex; }
            cpy(sv.save,sb,0x190);
            n=orig(st,S,s,m,0,maxw);
            if(n>cap){
                m=n-cap; b=0; hi=NE1; mx=NQ1; if(m>NQ1){ b=NE1; hi=NE; mx=NQ2; } if(m>mx)m=mx;
                if(own>=b&&own<hi) b=own; else for(i=b+1;i<hi;i++) if((int)(ENT(sv.pool,i)->stamp-ENT(sv.pool,b)->stamp)<0) b=i;
                E=ENT(sv.pool,b); if(b!=own) E->mark=0;
                for(i=0;i<cap;i++) cpy((u8*)&a[i]+8,(u8*)&S[i]+8,0x3c);
                cpy(E->q,&S[cap],m*0x48);
                cpy(E->uv,T->uv,16); E->x=T->x; E->y=T->y; E->x2=T->x2; E->y2=T->y2; E->tex=(u32)T->tex; E->n=m; E->stamp=++sv.tick;
                if(b!=own){ if(own>=0) drop(own); sv.serial++; E->own=a; E->mark=0x51000000u|((sv.serial&0x1ffff)<<7)|b; T->mark=E->mark; }
                return cap;
            }
            cpy(sb,sv.save,0x190);
        }
    }
    if(own>=0){ a[cap-1].mark=0; drop(own); }
plain:
    return orig(st,a,s,cap,w4,maxw);
}

int builder(void*st,Quad*a,const char*s,int cap,int w4,float maxw,u32 ra,u8*x19,float d9){
    int n,i; float ow=0; const Site*t;
    if(a&&s&&cap>0&&*s) for(t=sites;*t;t++) if(*t>>12==SKEY(ra)){
        float W=SW(*t); for(i=0;i<0x4fc&&s[i];i++) sv.buf[i]=s[i]; sv.buf[i]=0;
        if(W==0) W=*(float*)(x19+0x90)-96.0f;
        if(W==1022) W=468.0f*d9;      /* hero select description: PS4 0xb3a150 wraps at (756 - 288) x scale, scale 1 or 0.85 (the caller keeps it in d9) */
        if(!s[i]&&W>0){ float*sc=&F(st,ST+0x54),r; s=sv.buf; r=wrapfit(st,sv.buf,sc,W,SL(*t));
            if(r<1){ ow=sc[0]; sc[0]*=r; F(st,ST+0x5c)*=r; F(st,ST+0x64)*=r; } }
        break; }
    n=core(st,a,s,cap,w4,maxw,ra,0);
    if(ow!=0) F(st,ST+0x54)=ow;
    return n;
}

/* draw routine for a quad that carries the overflow mark: every extra letter is a copy of the live last letter
   (texture, depth, drawing flags, alpha), only its shape, colour and place relative to that letter are stored */
Quad*drawmark(Quad*q,void*ctx,void*list,Draw*draw_orig){
    Quad*r=draw_orig(q,ctx,list),t; const Quad*p; Entry*E; u32 b=q->mark&0x7f; int i; float sx,sy,ox,oy;
    if(!sv.pool||b>=NE||(q->flags&0x80)) return r;
    E=ENT(sv.pool,b); if(E->mark!=q->mark) return r;
    for(i=0;i<4;i++) if(((u32*)E->uv)[i]!=((u32*)q->uv)[i]) return r;
    E->stamp=++sv.tick;
    sx=(q->x2-q->x)/(E->x2-E->x); sy=(q->y2-q->y)/(E->y2-E->y);
    if(!(sx>=0&&sx<8&&sy>=0&&sy<8)) return r;
    ox=q->x-E->x*sx; oy=q->y-E->y*sy;          /* exactly 0 while the text has not moved */
    for(i=0,p=E->q;i<(int)E->n;i++,p++){
        if(p->flags&0x80) continue;
        cpy(&t,q,0x48); t.mark=0; if((u32)p->tex!=E->tex) t.tex=p->tex;
        cpy(t.uv,p->uv,16);
        t.x=p->x*sx+ox; t.x2=p->x2*sx+ox; t.y=p->y*sy+oy; t.y2=p->y2*sy+oy;
        t.c1=(p->c1&0xffffff)|(q->c1&0xff000000); t.c2=(p->c2&0xffffff)|(q->c2&0xff000000);
        draw_orig(&t,ctx,list); }
    return r;
}
