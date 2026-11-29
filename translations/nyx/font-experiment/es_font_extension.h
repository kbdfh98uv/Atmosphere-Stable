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
    lv_font_glyph_dsc_t glyphs[ES_LOWER_COUNT];
    uint8_t pixels[ES_LOWER_COUNT * ES_GLYPH_STRIDE];
} es_font_page_t;

static es_font_page_t es_interui20, es_interui30, es_ubuntu;
static es_font_page_t es_interui20_upper, es_interui30_upper, es_ubuntu_upper;

static void es_font_extend_page(lv_font_t *base, es_font_page_t *ext, unsigned first, unsigned offset, unsigned count)
{
    static const char originals[] = "aeiouun!?AEIOUUN";
    memset(ext, 0, sizeof(*ext));
    if (base->bpp != 8 || base->h_px > 30) return;
    for (unsigned i = 0; i < count; ++i) {
        unsigned c = (unsigned char)originals[offset + i];
        int16_t w = base->get_width(base, c);
        const uint8_t *src = base->get_bitmap(base, c);
        if (w <= 0 || w > 32 ||
            !es_compose_glyph(ext->pixels + i * ES_GLYPH_STRIDE,
                             src, (unsigned)w, base->h_px, offset + i))
            return;
        ext->glyphs[i].w_px = (unsigned)w;
        ext->glyphs[i].glyph_index = i * ES_GLYPH_STRIDE;
    }
    ext->page.unicode_first = first;
    ext->page.unicode_last = first + count - 1;
    ext->page.glyph_bitmap = ext->pixels;
    ext->page.glyph_dsc = ext->glyphs;
    ext->page.get_bitmap = lv_font_get_bitmap_continuous;
    ext->page.get_width = lv_font_get_width_continuous;
    ext->page.h_px = base->h_px;
    ext->page.bpp = base->bpp;
    ext->page.monospace = base->monospace;
    ext->page.glyph_cnt = count;
    lv_font_add(&ext->page, base);
}

static void es_font_extend(lv_font_t *base, es_font_page_t *lower, es_font_page_t *upper)
{
    es_font_extend_page(base, lower, ES_GLYPH_FIRST, 0, ES_LOWER_COUNT);
    /* A0-A6 overlap button-map control prefixes. Only reviewed label and
       message-body literals may contain them; never button maps. */
    es_font_extend_page(base, upper, ES_UPPER_FIRST, ES_LOWER_COUNT, ES_UPPER_COUNT);
}
