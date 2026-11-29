"""Exercise the pinned LVGL letter renderer with real Nyx font bitmaps.

Uses the original lv_vletter, font lookups, and byte decoder, compiled on the
host with a small virtual-display adapter. No emulation of Switch hardware.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
from audit_nyx_glyphs import ROOT, FONT_DIR, ORIGINALS, load_resources, read_font

def function(code,name):
    match=re.search(r"^[^\n;{}]*\b"+re.escape(name)+r"\([^;{}]*?\)\s*\n\{.*?^\}",code,re.M|re.S)
    if not match:
        raise ValueError("Missing upstream function: "+name)
    return match[0]

def generate(source):
    font_header=(source/"bdk/libs/lvgl/lv_misc/lv_font.h").read_text()
    font_code=(source/"bdk/libs/lvgl/lv_misc/lv_font.c").read_text()
    draw=(source/"bdk/libs/lvgl/lv_draw/lv_draw_vbasic.c").read_text()
    txt=(source/"bdk/libs/lvgl/lv_misc/lv_txt.c").read_text()
    types=[]
    for name in ("lv_font_glyph_dsc_t","lv_font_t"):
        pattern=r"typedef struct(?: _lv_font_struct)?\s*\{[^}]*\}\s*"+name+r";"
        match=re.search(pattern,font_header)
        if not match:
            raise ValueError("Missing upstream type "+name)
        types.append(match[0])
    functions=[function(font_code,name) for name in ("lv_font_add","lv_font_is_monospace",
          "lv_font_get_bitmap","lv_font_get_width","lv_font_get_real_width","lv_font_get_bpp",
          "lv_font_get_bitmap_continuous","lv_font_get_width_continuous")]
    functions.append(function(font_header,"lv_font_get_height"))
    functions.append(function(txt,"lv_txt_ascii_next"))
    resources=load_resources()
    data=[]
    for name,macro in (("interui_20","USE_INTERUI_20"),("interui_30","USE_INTERUI_30"),("ubuntu_mono","USE_UBUNTU_MONO")):
        glyphs,_=read_font(source,name,macro,resources)
        mono=int(re.search(r"\.monospace\s*=\s*(\d+)",(source/FONT_DIR/(name+".c")).read_text())[1])
        pixels=bytearray()
        desc={}
        for char,(width,height,bitmap) in zip(ORIGINALS,glyphs):
            if char not in desc:
                desc[char]=(width,len(pixels))
                pixels.extend(bitmap)
        data.append("static const uint8_t "+name+"_pixels[]={"+",".join(map(str,pixels))+"};")
        data.append("static const lv_font_glyph_dsc_t "+name+"_dsc[95]={"+
                    ",".join("[%d]={%d,%d}"%(ord(c)-32,w,i) for c,(w,i) in desc.items())+"};")
        data.append("static lv_font_t "+name+"={.unicode_first=32,.unicode_last=126,"
                    ".glyph_bitmap="+name+"_pixels,.glyph_dsc="+name+"_dsc,"
                    ".get_bitmap=lv_font_get_bitmap_continuous,.get_width=lv_font_get_width_continuous,"
                    ".h_px="+str(height)+",.bpp=8,.monospace="+str(mono)+",.glyph_cnt=95};")
    return ('#include <stdint.h>\n#include <stdbool.h>\n#include <stddef.h>\n#include <assert.h>\n#include <stdio.h>\n#include <string.h>\n'
            +"\n".join(types+functions)+"\n"
            +'#define LV_TXT_UTF8 0\n#define LV_FONT_QUALITY 8\n#define LV_SYMBOL_GLYPH_LAST 0xF1\n'
            +'#include "es_font_extension.h"\n'
            +(ROOT/"stable/host-nyx/vdb_adapter.h").read_text()+"\n"
            +function(draw,"lv_vletter")+"\n"+"\n".join(data)+"\n"
            +(ROOT/"stable/host-nyx/test_framebuffer.c").read_text())

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        program=tmp/"render.c"
        program.write_text(generate(a.source),encoding="utf-8")
        for sign in ("signed","unsigned"):
            binary=tmp/("render-"+sign)
            subprocess.run(["cc","-std=c99","-f"+sign+"-char","-fsanitize=address,undefined",
                            "-I",str(ROOT/"translations/nyx/font-experiment"),
                            str(program),"-o",str(binary)],check=True)
            subprocess.run([str(binary)],check=True)
