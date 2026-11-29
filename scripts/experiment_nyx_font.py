"""Opt-in font experiment, applied only after the regular Nyx translation."""
import argparse
import hashlib
import json
import re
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
    # Apply only exact reviewed display calls after the ASCII localization.
    manifest = json.loads((HERE / "accented-display.json").read_text(encoding="utf-8"))
    changes = []
    total = 0
    literal = r'"(?:\\.|[^"\\])*"'
    escapes = r'\\(?:[0-7]{3}|x[0-9A-Fa-f]+|.)'
    for item in manifest["files"]:
        path = source / item["path"]
        labels = path.read_text(encoding="utf-8")
        for rule in item["rules"]:
            old, new, expected = rule["old"], rule["new"], rule["count"]
            if not re.match(r'^lv_(?:label_set_(?:static_)?text|mbox_set_text)\(', old):
                raise ValueError("Not a display call")
            if re.sub(literal, '""', old) != re.sub(literal, '""', new):
                raise ValueError("Nonliteral syntax changed")
            old_escapes = re.findall(escapes, old)
            new_escapes = [e for e in re.findall(escapes, new)
                           if not re.fullmatch(r'\\(?:36[2-7]|37[0-2])', e)]
            if old_escapes != new_escapes:
                raise ValueError("Original escape changed")
            if labels.count(old) != expected:
                raise ValueError(f"Unexpected display count: {old[:80]} ({labels.count(old)})")
            labels = labels.replace(old, new)
            total += expected
        changes.append((path, labels))
    builtin.write_text(txt, encoding="utf-8")
    for path, labels in changes:
        path.write_text(labels, encoding="utf-8")
    for name in ("es_glyph_compose.h", "es_font_extension.h"):
        (builtin.parent / name).write_bytes((HERE / name).read_bytes())
    print(f"Font experiment: 9 glyphs, 3 font pages; {total} display calls accented.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    patch(parser.parse_args().source)
