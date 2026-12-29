/* dspenc.c - raw s16le mono PCM (stdin) -> DSP-ADPCM (stdout).
 * Output: 16 x int16 LE coefficients, then the 8-byte ADPCM frames.
 * Uses the DSP-ADPCM encoder in grok.c by jackoalan (MIT licence). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void DSPCorrelateCoefs(const short* source, int samples, short* coefs);
void DSPEncodeFrame(short* source, int samples, unsigned char* dest, const short coefs[8][2]);
int main(void){
    size_t cap=1<<20, n=0; short *s=malloc(cap*2);
    for(;;){ if(n==cap){cap*=2;s=realloc(s,cap*2);} size_t r=fread(s+n,2,cap-n,stdin); if(!r)break; n+=r; }
    short coefs[16]; DSPCorrelateCoefs(s,(int)n,coefs); fwrite(coefs,2,16,stdout);
    short buf[16]={0}; unsigned char out[8];
    for(size_t p=0;p<n;p+=14){
        int k=(int)((n-p)<14?(n-p):14);
        memset(buf+2,0,28); memcpy(buf+2,s+p,k*2);
        DSPEncodeFrame(buf,14,out,(const short(*)[2])coefs);
        fwrite(out,1,8,stdout);
        buf[0]=buf[14]; buf[1]=buf[15];
    }
    return 0;
}
