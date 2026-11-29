"""Audit Spanish experimental glyphs using the pinned official Nyx resources."""
import argparse
import ctypes
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import urllib.request
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = "bdk/libs/lvgl/lv_fonts"
ORIGINALS = "aeiouun!?AEIOUUN"
CHARACTERS = "áéíóúüñ¡¿ÁÉÍÓÚÜÑ"

def load_resources():
    manifest = json.loads((ROOT / "stable/components.json").read_text(encoding="utf-8"))
    asset = next(a for a in manifest["assets"] if a["id"] == "hekate-nyx")
    with urllib.request.urlopen(asset["url"], timeout=90) as response:
        data = response.read(64 * 1024 * 1024 + 1)
    if len(data) > 64 * 1024 * 1024 or hashlib.sha256(data).hexdigest() != asset["sha256"]:
        raise ValueError("Official resource archive digest mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        matches = [i for i in archive.infolist() if i.filename == "bootloader/sys/res.pak"]
        if len(matches) != 1 or matches[0].file_size > 64 * 1024 * 1024:
            raise ValueError("Unexpected resource archive layout")
        return archive.read(matches[0])

def read_font(source, name, macro, resources):
    code = (source / FONT_DIR / (name + ".c")).read_text(encoding="utf-8")
    match = re.search(r"#elif\s+" + re.escape(macro) + r"\s*==\s*8\s*\n(.*?)#endif", code, re.S)
    if not match:
        raise ValueError("Missing 8bpp table: " + name)
    entries = re.findall(r"\.w_px\s*=\s*(\d+)\s*,\s*\.glyph_index\s*=\s*(\d+)", match[1])
    if len(entries) != 95:
        raise ValueError(f"{name}: expected 95 ASCII glyphs, found {len(entries)}")
    h = int(re.search(r"\.h_px\s*=\s*(\d+)", code)[1])
    address = re.search(r"\.glyph_bitmap\s*=\s*\(const uint8_t \*\)\(NYX_RES_ADDR(?:\s*\+\s*(0x[0-9A-Fa-f]+))?\)", code)
    if not address:
        raise ValueError("Missing resource offset")
    offset = int(address[1] or "0", 0)
    glyphs = []
    for char in ORIGINALS:
        width, index = map(int, entries[ord(char) - 32])
        start = offset + index
        end = start + width * h
        if not (0 < width <= 32 and 12 <= h <= 30 and 0 <= start < end <= len(resources)):
            raise ValueError(f"Out-of-range glyph: {name} {char}")
        bitmap = resources[start:end]
        if not any(bitmap):
            raise ValueError(f"Blank base glyph: {name} {char}")
        glyphs.append((width, h, bitmap))
    return glyphs, offset

def bounds(pixels, w, h):
    rows = [y for y in range(h) if any(pixels[y*w:(y+1)*w])]
    if not rows:
        raise ValueError("Blank composed glyph")
    return [min(rows), max(rows)]

def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

def preview(path, fonts):
    # White glyphs on dark background, four-times enlarged. Each font has two
    # rows (original, composed); glyph order is recorded in the JSON report.
    scale, cell_w, cell_h = 4, 40, 40
    width, height = len(CHARACTERS)*cell_w*scale, 2*len(fonts)*cell_h*scale
    pixels = bytearray([24]) * (width * height)
    for f, glyphs in enumerate(fonts):
        for i, (w, h, original, composed) in enumerate(glyphs):
            for row, bitmap in enumerate((original, composed)):
                x0 = (i*cell_w + (cell_w-w)//2)*scale
                y0 = ((f*2+row)*cell_h + (cell_h-h)//2)*scale
                for y in range(h):
                    for x in range(w):
                        level = 24 + bitmap[y*w+x]*231//255
                        for dy in range(scale):
                            at = (y0+y*scale+dy)*width + x0+x*scale
                            pixels[at:at+scale] = bytes([level])*scale
    raw = b"".join(b"\x00"+pixels[y*width:(y+1)*width] for y in range(height))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)) +
                     png_chunk(b"IDAT", zlib.compress(raw, 9)) + png_chunk(b"IEND", b""))

def audit(source, output):
    output.mkdir(parents=True, exist_ok=False)
    resources = load_resources()
    report = {"status":"host-render-preview-not-hardware", "resource_sha256":hashlib.sha256(resources).hexdigest(),
              "columns":list(CHARACTERS), "rows":"original then composed for each font", "fonts":[]}
    all_glyphs = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        wrapper = tmp / "compose.c"
        wrapper.write_text('#include "es_glyph_compose.h"\n'
                           'int compose(uint8_t *dst, const uint8_t *src, unsigned w, unsigned h, unsigned kind) '
                           '{ return es_compose_glyph(dst,src,w,h,kind); }\n', encoding="utf-8")
        library = tmp / "compose.so"
        subprocess.run(["cc","-std=c99","-Wall","-Wextra","-Werror","-shared","-fPIC",
                        "-I",str(ROOT/"translations/nyx/font-experiment"),str(wrapper),"-o",str(library)],check=True)
        compose = ctypes.CDLL(str(library)).compose
        byte_ptr = ctypes.POINTER(ctypes.c_uint8)
        compose.argtypes = [byte_ptr, byte_ptr, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint]
        compose.restype = ctypes.c_int
        for name, macro in (("interui_20","USE_INTERUI_20"),("interui_30","USE_INTERUI_30"),("ubuntu_mono","USE_UBUNTU_MONO")):
            glyphs, offset = read_font(source,name,macro,resources)
            record = {"name":name,"resource_offset":offset,"glyphs":[]}
            sample = []
            for kind, (w,h,original) in enumerate(glyphs):
                src = (ctypes.c_uint8*(w*h)).from_buffer_copy(original)
                dest = (ctypes.c_uint8*(w*h+32))(*([0xA5]*(w*h+32)))
                if compose(dest,src,w,h,kind) != 1:
                    raise ValueError(f"Composition failed: {name} {CHARACTERS[kind]}")
                generated = bytes(dest[:w*h])
                if bytes(dest[w*h:]) != b"\xa5"*32 or bytes(src) != original:
                    raise ValueError("Buffer or input modification outside contract")
                before, after = bounds(original,w,h), bounds(generated,w,h)
                if kind < 7 and (after[1] != before[1] or after[0] >= before[0]):
                    # The accent can be inside the original bounds when removing
                    # the dot on i. Report, do not pretend visual correctness.
                    if kind != 2 or after[1] != before[1]:
                        raise ValueError(f"Accent baseline/extent changed: {name} {CHARACTERS[kind]}")
                if kind >= 9:
                    band = h >= 26 and 5 or 4
                    body_start = max(before[0], band)
                    if after[1] != before[1] or any(generated[(body_start-1)*w:body_start*w]):
                        raise ValueError("Uppercase baseline or accent gap")
                    if not any(generated[:(body_start-1)*w]) or not any(generated[body_start*w:]):
                        raise ValueError("Missing accent or uppercase body")
                if generated == original:
                    raise ValueError("Glyph unchanged")
                if kind in (7,8) and generated != original[::-1]:
                    raise ValueError("Inverted punctuation differs from expected rotation")
                record["glyphs"].append({"char":CHARACTERS[kind],"base":ORIGINALS[kind],"width":w,
                                        "height":h,"base_rows":before,"composed_rows":after})
                sample.append((w,h,original,generated))
            all_glyphs.append(sample)
            report["fonts"].append(record)
    preview(output/"glyph-preview.png",all_glyphs)
    (output/"glyph-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("48 actual-resource glyph compositions verified; visual and device review still required.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    audit(args.source,args.output)
