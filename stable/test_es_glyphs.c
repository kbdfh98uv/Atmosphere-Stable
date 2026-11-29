/* SPDX-License-Identifier: GPL-2.0-only */
#include <assert.h>
#include "es_glyph_compose.h"
int main(void)
{
    uint8_t src[32 * 30] = {0}, dst[32 * 30];
    assert(ES_GLYPH_FIRST > 0xF1 && ES_GLYPH_LAST < 0xFF);
    for (unsigned h = 20; h <= 30; h += 10)
        for (unsigned w = 1; w <= 32; ++w) {
            memset(src, 0, sizeof(src));
            for (unsigned y = 3; y < h - 2; ++y)
                src[y * w + w / 2] = 255;
            for (unsigned kind = 0; kind < ES_GLYPH_COUNT; ++kind) {
                memset(dst, 0xA5, sizeof(dst));
                assert(es_compose_glyph(dst, src, w, h, kind));
                unsigned ink = 0;
                for (unsigned i = 0; i < w * h; ++i) ink |= dst[i];
                assert(ink);
                for (unsigned i = w * h; i < sizeof(dst); ++i)
                    assert(dst[i] == 0xA5);
                if (kind == 7 || kind == 8)
                    for (unsigned i = 0; i < w * h; ++i)
                        assert(dst[i] == src[w * h - i - 1]);
            }
        }
    assert(!es_compose_glyph(dst, src, 33, 30, 0));
    assert(!es_compose_glyph(dst, src, 1, 31, 0));
    assert(!es_compose_glyph(dst, src, 1, 20, ES_GLYPH_COUNT));
    return 0;
}
