"""Opt-in font experiment, applied only after the regular Nyx translation."""
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "translations/nyx/font-experiment"
PINNED = {
    "bdk/libs/lvgl/lv_fonts/lv_font_builtin.c": "75eacc43bdcf22ef9773a82fcf16f2f8d87f55c53c08de7c58b8d0129839da27",
    "bdk/libs/lvgl/lv_misc/lv_symbol_def.h": "8dfbbf603a5232717ac5543306d50252dd81a1cafa42db630202bc9fc832f7dd",
    "bdk/libs/lv_conf.h": "8c0bffc90855f959c4922f12c5c31e7d2242b58ddbb3326e6a95be0df7482f36",
}

def patch(source):
    for relative, digest in PINNED.items():
        if hashlib.sha256((source / relative).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Font source mismatch: {relative}")
    builtin = source / "bdk/libs/lvgl/lv_fonts/lv_font_builtin.c"
    txt = builtin.read_text(encoding="utf-8")
    marker = '#include "lv_font_builtin.h"'
    if txt.count(marker) != 1:
        raise ValueError("Missing include")
    txt = txt.replace(marker, marker + '\n#include "es_font_extension.h"')
    for base, ext in (("interui_20", "es_interui20"), ("interui_30", "es_interui30"), ("ubuntu_mono", "es_ubuntu")):
        old = f"lv_font_add(&{base}, NULL);"
        if txt.count(old) != 1:
            raise ValueError(f"Unexpected initialization: {base}")
        txt = txt.replace(old, old + f"\n    es_font_extend(&{base}, &{ext});")
    # Only change existing translated diagnostic labels; do not use these
    # byte values as a keyboard or button-map control prefix.
    info = source / "nyx/nyx_gui/frontend/gui_info.c"
    labels = info.read_text(encoding="utf-8")
    edits = [
        ("Mes/ano:", r"Mes/a\370o:", 2),
        ("Medidor de bateria:", r"Medidor de bater\364a:", 1),
        ("Temp. bateria:", r"Temp. bater\364a:", 1),
        ("Vel. bus max.:", r"Vel. bus m\362x.:", 2),
        ("Limite corriente entrada:", r"L\364mite corriente entrada:", 1),
        ("Estado conexion:", r"Estado conexi\365n:", 1),
    ]
    for old, new, expected in edits:
        if labels.count(old) != expected:
            raise ValueError(f"Unexpected diagnostic label count: {old} ({labels.count(old)})")
        labels = labels.replace(old, new)
    builtin.write_text(txt, encoding="utf-8")
    info.write_text(labels, encoding="utf-8")
    for name in ("es_glyph_compose.h", "es_font_extension.h"):
        (builtin.parent / name).write_bytes((HERE / name).read_bytes())
    print("Font experiment: 9 glyphs, 3 font pages; only diagnostic labels enabled.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    patch(parser.parse_args().source)
