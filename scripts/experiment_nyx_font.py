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
        txt = txt.replace(old, old + f"\n    es_font_extend(&{base}, &{ext}, &{ext}_upper);")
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
            direct = re.match(r'^lv_(?:label_set_(?:static_)?text|mbox_set_text)\(', old)
            buffer = (rule.get("kind") == "display-buffer"
                      and path.name in ("fe_emmc_tools.c", "fe_emummc_tools.c", "gui_tools.c", "gui_options.c", "gui_info.c", "gui_emummc_tools.c", "gui_tools_partition_manager.c")
                      and re.match(r'^(?:s_printf|strcpy|strcat)\(\s*(?:gui->txt_buf|txt_buf2?)(?:\s*\+\s*(?:orig_msg_len|strlen\(txt_buf2?\)))?\s*,', old))
            if not (direct or buffer):
                raise ValueError("Not a reviewed display call or buffer")
            if re.search(r'\\24[0-6]', new) and not direct:
                raise ValueError("Uppercase private bytes allowed only in direct display calls")
            if buffer:
                def widths(text):
                    return [len(re.sub(escapes, 'x', v))-2 for v in re.findall(literal, text)]
                before, after = widths(old), widths(new)
                if len(after) != len(before) or any(b > a for a,b in zip(before,after)):
                    raise ValueError("Display buffer grew")
            if re.sub(literal, '""', old) != re.sub(literal, '""', new):
                raise ValueError("Nonliteral syntax changed")
            old_escapes = re.findall(escapes, old)
            new_escapes = [e for e in re.findall(escapes, new)
                           if not re.fullmatch(r'\\(?:36[2-7]|37[0-2]|24[0-6])', e)]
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
    print(f"Font experiment: 16 glyphs, 6 font pages; {total} display calls accented.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    patch(parser.parse_args().source)
