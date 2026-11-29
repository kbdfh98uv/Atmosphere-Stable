/* SPDX-License-Identifier: GPL-2.0-only */
#ifndef STABLE_ES_GLYPH_COMPOSE_H
#define STABLE_ES_GLYPH_COMPOSE_H
#include <stdint.h>
#include <string.h>

#define ES_LOWER_COUNT 9
#define ES_UPPER_COUNT 7
#define ES_GLYPH_COUNT (ES_LOWER_COUNT + ES_UPPER_COUNT)
#define ES_UPPER_FIRST 0xA0u
#define ES_UPPER_LAST (ES_UPPER_FIRST + ES_UPPER_COUNT - 1u)
#define ES_GLYPH_FIRST 0xF2u
#define ES_GLYPH_LAST (ES_GLYPH_FIRST + ES_LOWER_COUNT - 1u)
#define ES_GLYPH_STRIDE (32u * 30u)

/* 8bpp row-major glyphs. Return 0 on unsupported dimensions. */
static int es_compose_glyph(uint8_t *dst, const uint8_t *src,
                            unsigned w, unsigned h, unsigned kind)
{
    if (!dst || !src || !w || w > 32 || h < 12 || h > 30 || kind >= ES_GLYPH_COUNT)
        return 0;
    memset(dst, 0, w * h);
    if (kind == 7 || kind == 8) {
        /* Invert ! or ? by rotating the existing glyph 180 degrees. */
        for (unsigned i = 0; i < w * h; ++i)
            dst[i] = src[w * h - 1 - i];
        return 1;
    }

    unsigned top = h, bottom = 0;
    for (unsigned y = 0; y < h; ++y)
        for (unsigned x = 0; x < w; ++x)
            if (src[y * w + x]) {
                if (y < top) top = y;
                if (y > bottom) bottom = y;
            }
    if (top == h) return 0;
    /* Remove the separate dot of lowercase i if one is present. */
    if (kind == 2) {
        unsigned gap = top;
        for (; gap < bottom; ++gap) {
            unsigned ink = 0;
            for (unsigned x = 0; x < w; ++x) ink |= src[gap * w + x];
            if (!ink) break;
        }
        if (gap < bottom && gap - top <= h / 4) {
            unsigned row = gap + 1;
            for (; row <= bottom; ++row) {
                unsigned ink = 0;
                for (unsigned x = 0; x < w; ++x) ink |= src[row * w + x];
                if (ink) break;
            }
            if (row <= bottom) top = row;
        }
    }
    const unsigned band = h >= 26 ? 5 : 4;
    unsigned start = top < band ? band : top;
    if (bottom < start) return 0;
    /* Preserve the baseline, resampling only when an accent needs room. */
    unsigned old_rows = bottom - top + 1, new_rows = bottom - start + 1;
    for (unsigned y = 0; y < new_rows; ++y)
        memcpy(dst + (start + y) * w,
               src + (top + (new_rows > 1 ? y * (old_rows - 1) / (new_rows - 1) : old_rows - 1)) * w, w);
    const unsigned ay = start - band;
    const unsigned cx = w / 2;
    if (kind == 5 || kind == 14) {
        /* Diaeresis, two dots. */
        unsigned left = w / 4, right = w - 1 - left;
        dst[ay * w + left] = dst[ay * w + right] = 255;
        dst[(ay + 1) * w + left] = dst[(ay + 1) * w + right] = 224;
    } else if (kind == 6 || kind == 15) {
        /* Tilde, with the two ends at different heights. */
        for (unsigned x = w / 5; x < w - w / 5; ++x) {
            unsigned y = ay + ((x < cx) ? 1u : 0u);
            dst[y * w + x] = 255;
        }
    } else {
        /* Acute accent, rising to the right. */
        unsigned left = cx ? cx - 1 : 0;
        unsigned right = cx + 1 < w ? cx + 1 : w - 1;
        dst[(ay + 2) * w + left] = 224;
        dst[(ay + 1) * w + cx] = 255;
        dst[ay * w + right] = 224;
    }
    return 1;
}
#endif
