/* Host test for adjacent Spanish glyphs using upstream byte decoder and renderer. */
static void verify_font(const char *name,lv_font_t *base)
{
    es_font_page_t lower,upper;
    base->next_page=NULL;
    es_font_extend(base,&lower,&upper);
    assert(base->next_page==&lower.page && lower.page.next_page==&upper.page);
    const char text[]="\362\363\364\365\366\367\370\371\372\240\241\242\243\244\245\246";
    memset(pixels,0,sizeof(pixels));
    pixels[0]=pixels[WIDTH*HEIGHT+1]=0xcafef00du;
    int x=4;uint32_t pos=0;lv_area_t mask=vdb.area;
    for(unsigned i=0;i<16;i++){
        unsigned letter=lv_txt_ascii_next(text,&pos);
        assert(letter==(i<9?0xf2+i:0xa0+i-9));
        unsigned w=lv_font_get_real_width(base,letter);
        unsigned advance=lv_font_get_width(base,letter);
        unsigned h=lv_font_get_height(base);
        const uint8_t *bitmap=lv_font_get_bitmap(base,letter);
        assert(bitmap&&w&&advance>=w&&h&&lv_font_get_bpp(base,letter)==8);
        int indent=lv_font_is_monospace(base,letter)?(advance-w)/2:0;
        left=x;right=x+advance-1;top=4;bottom=top+h-1;
        assert(right<WIDTH&&bottom<HEIGHT);
        lv_point_t at={x,top};
        lv_vletter(&at,&mask,base,letter,0xffffffffu,LV_OPA_COVER);
        unsigned visible=0;
        for(unsigned row=0;row<h;row++){
            for(unsigned col=0;col<advance;col++){
                unsigned expected=col>=(unsigned)indent&&col<(unsigned)indent+w?
                    bitmap[row*w+col-indent]:0;
                assert(vdb.buf[(top+row)*WIDTH+x+col]==expected);
                visible+=expected!=0;
            }
        }
        assert(visible>0);
        x+=advance;
    }
    assert(pos==16&&lv_txt_ascii_next(text,&pos)==0);
    for(int y=0;y<HEIGHT;y++)
        for(int col=0;col<WIDTH;col++)
            if(y<4||y>=4+base->h_px||col<4||col>=x)
                assert(vdb.buf[y*WIDTH+col]==0);
    assert(pixels[0]==0xcafef00du&&pixels[WIDTH*HEIGHT+1]==0xcafef00du);
    printf("%s: 16 adjacent glyphs, exact framebuffer pixels, no clipping or overlap\n",name);
}
int main(void)
{
    verify_font("InterUI20",&interui_20);
    verify_font("InterUI30",&interui_30);
    verify_font("UbuntuMono",&ubuntu_mono);
    return 0;
}
