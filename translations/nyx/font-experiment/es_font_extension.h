/* SPDX-License-Identifier: GPL-2.0-only
 * Experimental Spanish glyph extension. No changes to button controls. */
#include "es_glyph_compose.h"

#if LV_TXT_UTF8 != 0 || LV_FONT_QUALITY != 8
#error "Spanish experiment requires original single-byte 8bpp fonts"
#endif
#if LV_SYMBOL_GLYPH_LAST >= ES_GLYPH_FIRST || ES_GLYPH_LAST >= 0xFF
#error "Spanish glyphs overlap existing symbols"
#endif

typedef struct {
    lv_font_t page;
    lv_font_glyph_dsc_t glyphs[ES_GLYPH_COUNT];
    uint8_t pixels[ES_GLYPH_COUNT * ES_GLYPH_STRIDE];
} es_font_page_t;

static es_font_page_t es_interui20, es_interui30, es_ubuntu;

static void es_font_extend(lv_font_t *base, es_font_page_t *ext)
{
    static const char originals[] = "aeiouun!?";
    memset(ext, 0, sizeof(*ext));
    if (base->bpp != 8 || base->h_px > 30) return;
    for (unsigned i = 0; i < ES_GLYPH_COUNT; ++i) {
        unsigned c = (unsigned char)originals[i];
        int16_t w = base->get_width(base, c);
        const uint8_t *src = base->get_bitmap(base, c);
        if (w <= 0 || w > 32 ||
            !es_compose_glyph(ext->pixels + i * ES_GLYPH_STRIDE,
                             src, (unsigned)w, base->h_px, i))
            return;
        ext->glyphs[i].w_px = (unsigned)w;
        ext->glyphs[i].glyph_index = i * ES_GLYPH_STRIDE;
    }
    ext->page.unicode_first = ES_GLYPH_FIRST;
    ext->page.unicode_last = ES_GLYPH_LAST;
    ext->page.glyph_bitmap = ext->pixels;
    ext->page.glyph_dsc = ext->glyphs;
    ext->page.get_bitmap = lv_font_get_bitmap_continuous;
    ext->page.get_width = lv_font_get_width_continuous;
    ext->page.h_px = base->h_px;
    ext->page.bpp = base->bpp;
    ext->page.monospace = base->monospace;
    ext->page.glyph_cnt = ES_GLYPH_COUNT;
    lv_font_add(&ext->page, base);
}
