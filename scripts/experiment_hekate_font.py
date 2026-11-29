"""Apply Hekate Spanish glyph extension after the pinned ASCII localization."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "translations/hekate/font-experiment"
GFX_SHA = "2422ec3d6453ff08993f9841ea1edc450f49b15efa95ae63b7d0a40d2a7cc805"

def patch(source):
    gfx = source / "bootloader/gfx/gfx.c"
    original = gfx.read_bytes()
    if hashlib.sha256(original).hexdigest() != GFX_SHA:
        raise ValueError("Hekate renderer differs from reviewed source")
    code = original.decode("utf-8")
    anchor = "\nvoid gfx_clear_grey(u8 color)"
    if code.count(anchor) != 1:
        raise ValueError("Font insertion point missing")
    code = code.replace(anchor, '\n#include "es_font_8x8.h"\n' + anchor)
    old = "if (c >= 32 && c <= 126)\n\t\t{\n\t\t\tu8 *cbuf = (u8 *)&_gfx_font[8 * (c - 32)];"
    new = "if (glyph)\n\t\t{\n\t\t\tconst u8 *cbuf = glyph;"
    if code.count(old) != 2:
        raise ValueError("Unexpected renderer paths")
    code = code.replace(old, new)
    marker = "void gfx_putc(char c)\n{"
    if code.count(marker) != 1:
        raise ValueError("Unexpected renderer entry")
    code = code.replace(marker, marker + "\n\tconst u8 *glyph = gfx_es_bitmap((unsigned char)c);")
    manifest = json.loads((HERE / "accented-display.json").read_text(encoding="utf-8"))
    changes = []
    literal = r'"(?:\\.|[^"\\])*"'
    tokens = r'\\(?:[0-7]{3}|x[0-9A-Fa-f]+|.)|%(?:[-+ 0-9.*lhz]*[A-Za-z%])'
    for item in manifest["files"]:
        path = source / item["path"]
        text = path.read_text(encoding="utf-8")
        for rule in item["rules"]:
            old, new, count = rule["old"], rule["new"], rule["count"]
            if re.sub(literal, '""', old) != re.sub(literal, '""', new):
                raise ValueError("Nonliteral code changed")
            new_tokens = [t for t in re.findall(tokens, new) if not re.fullmatch(r'\\(?:36[2-7]|37[0-2]|24[0-6])', t)]
            if new_tokens != re.findall(tokens, old):
                raise ValueError("Format or escape changed")
            if text.count(old) != count or not new.isascii():
                raise ValueError(f"Unexpected rule count: {old}")
            text = text.replace(old, new)
        changes.append((path,text))
    gfx.write_text(code,encoding="utf-8")
    (gfx.parent/"es_font_8x8.h").write_bytes((HERE/"es_font_8x8.h").read_bytes())
    for path,text in changes:
        path.write_text(text,encoding="utf-8")
    print("Hekate Spanish glyphs: 16 characters in both console sizes.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    patch(p.parse_args().source)
