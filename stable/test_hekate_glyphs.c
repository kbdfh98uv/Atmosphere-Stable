/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "gfx.h"

#define W 288
#define H 48
static uint32_t storage[W*H+2];
#define FG 0xffffffffu
#define BG 0xff000000u

static void reset(unsigned size) {
    storage[0] = storage[W*H+1] = 0xdeadbeefu;
    memset(storage+1,0,W*H*sizeof(uint32_t));
    gfx_init_ctxt(storage+1,W,H,W);
    gfx_con_init();
    gfx_con_setcol(FG,1,BG);
    gfx_con.fntsz=size;
}
static uint8_t sample(unsigned x,unsigned y,unsigned scale) {
    uint8_t row=0;
    for(unsigned j=0;j<8;j++) {
        uint32_t p=storage[1+y*W+x+j*scale];
        assert(p==FG||p==BG);
        if(p==FG) row|=1u<<j;
        for(unsigned dx=0;dx<scale;dx++)
            for(unsigned dy=0;dy<scale;dy++)
                assert(storage[1+(y+dy)*W+x+j*scale+dx]==p);
    }
    return row;
}
int main(void) {
    static const uint8_t expected[16][8]={
        {0x30,0x18,0x3c,0x60,0x7c,0x66,0x7c,0},
        {0x30,0x18,0x3c,0x66,0x7e,0x06,0x3c,0},
        {0x30,0x18,0,0x1c,0x18,0x18,0x3c,0},
        {0x30,0x18,0x3c,0x66,0x66,0x66,0x3c,0},
        {0x30,0x18,0x66,0x66,0x66,0x66,0x7c,0},
        {0x66,0,0x66,0x66,0x66,0x66,0x7c,0},
        {0x4c,0x32,0x3e,0x66,0x66,0x66,0x66,0},
        {0,0x18,0,0x18,0x18,0x0c,0x0c,0},
        {0,0x18,0,0x18,0x0c,0x66,0x3c,0},
    {0x30,0x00,0x3c,0x66,0x7e,0x66,0x66,0x00},
    {0x30,0x00,0x7e,0x06,0x3e,0x06,0x7e,0x00},
    {0x30,0x00,0x3c,0x18,0x18,0x18,0x3c,0x00},
    {0x30,0x00,0x3c,0x66,0x66,0x66,0x3c,0x00},
    {0x30,0x00,0x66,0x66,0x66,0x66,0x3c,0x00},
    {0x66,0x00,0x66,0x66,0x66,0x66,0x3c,0x00},
    {0x34,0x00,0x66,0x6e,0x76,0x66,0x66,0x00},
    };
    const char text[]="\362\363\364\365\366\367\370\371\372\240\241\242\243\244\245\246";
    for(unsigned size=8;size<=16;size+=8) {
        unsigned scale=size/8;
        reset(size);
        gfx_printf("%s",text);
        assert(gfx_con.x==16*size);
        for(unsigned k=0;k<16;k++)
            for(unsigned y=0;y<8;y++)
                assert(sample(k*size,y*scale,scale)==expected[k][y]);
        for(unsigned k=9;k<16;k++) {
            assert(sample(k*size,0,scale)!=0);
            assert(sample(k*size,scale,scale)==0);
        }
        gfx_putc((char)0xfb);
        assert(gfx_con.x==16*size);
        gfx_putc('\n');
        assert(gfx_con.x==0&&gfx_con.y==size);
        gfx_putc('A');
        const uint8_t ascii_a[]={0,0x3c,0x66,0x7e,0x66,0x66,0x66,0};
        for(unsigned y=0;y<8;y++) assert(sample(0,size+y*scale,scale)==ascii_a[y]);
        assert(storage[0]==0xdeadbeefu&&storage[W*H+1]==0xdeadbeefu);
    }
    puts("Hekate framebuffer: 16 glyphs at 8px and 16px, ASCII, control bytes and guards OK");
    return 0;
}
