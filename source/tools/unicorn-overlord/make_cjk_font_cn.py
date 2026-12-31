#!/usr/bin/env python3
"""Regenerate CJK font atlas from official base, charset = dynamic CN names
+ every Chinese char in localized manifest/module. Latin records untouched."""
import json, re, struct, zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = "/opt/peanuts-work/unicorn-src"
PKG = f"{ROOT}/source/packages/UnicornOverlord/dualscreen"
OFFICIAL = "/opt/peanuts-work/unicorn/official/010069401ADB8000-UnicornOverlord-1.0.0.dsmod.zip"

z = zipfile.ZipFile(OFFICIAL)
mfnt = z.read("dualscreen/font.mfnt")
import io
atlas = Image.open(io.BytesIO(z.read("dualscreen/font.png"))).convert("RGBA")
count = struct.unpack_from("<I", mfnt, 0x20)[0]
rec_off = struct.unpack_from("<I", mfnt, 0x28)[0]
records = [mfnt[rec_off + i * 14: rec_off + (i + 1) * 14] for i in range(count)]
print("official atlas", atlas.size, "records", count)

chars = set()
# dynamic names (same scope as 1.0.1)
for name, lim in [("UcCharaList.fms", 256), ("UcClassList.fms", 80),
                  ("UcQuestList.fms", 188)]:
    for line in open(f"/opt/peanuts-work/unicorn/cn-text/{name}.txt", encoding="utf-8"):
        if "\t" not in line:
            continue
        i, s = line.rstrip("\n").split("\t", 1)
        if i.isdigit() and int(i) < lim:
            chars.update(s)
for line in open("/opt/peanuts-work/unicorn/cn-text/UcSysMsg.fms.txt", encoding="utf-8"):
    if "\t" not in line:
        continue
    i, s = line.rstrip("\n").split("\t", 1)
    if i.isdigit() and int(i) in list(range(1215, 1220)) + [1227]:
        chars.update(s)
# all localized UI text
for path in [f"{PKG}/manifest.json",
             f"{ROOT}/source/native/modules/010054B01AD92000.cpp",
             f"{ROOT}/source/native/modules/uo_data.h"]:
    chars.update(open(path, encoding="utf-8").read())
chars = {c for c in chars if ord(c) > 0xFF}
chars.update("，。、·：；？！（）《》「」『』—…％～·")
maxcp = max(ord(c) for c in chars)
print("cjk chars", len(chars), "maxcp", hex(maxcp))

CELL = 64
COLS = atlas.width // CELL
rows = (len(chars) + COLS - 1) // COLS
new_h = atlas.height + rows * CELL
new = Image.new("RGBA", (atlas.width, new_h), (0, 0, 0, 0))
new.paste(atlas, (0, 0))
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 54, index=2)
need = maxcp - 0x20 + 2
while len(records) < need:
    records.append(b"\0" * 14)
missing = []
for idx, ch in enumerate(sorted(chars)):
    cx = (idx % COLS) * CELL
    cy = atlas.height + (idx // COLS) * CELL
    tmp = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((CELL // 2, CELL // 2), ch, font=font, fill=(255, 255, 255, 255), anchor="mm")
    bbox = tmp.getbbox()
    if not bbox:
        # blank glyph (e.g. U+3000): 1x1 record with CJK advance, like Latin space
        records[ord(ch) - 0x20 + 1] = struct.pack("<HHHHhhH", 0, atlas.height - 1, 1, 1, 0, 0, 56)
        missing.append(ch)
        continue
    glyph = tmp.crop(bbox)
    gx = cx + (CELL - glyph.width) // 2
    gy = cy + (CELL - glyph.height) // 2
    new.paste(glyph, (gx, gy), glyph)
    bx = (56 - glyph.width) // 2
    # bearing_y = baseline-to-ink-top. It must follow each glyph's natural
    # position in the em box: a fixed 58 top-aligns short glyphs (one, dashes,
    # CJK punctuation) with full-height chars so they float high. Measure the
    # ink top against a known baseline (anchor "ms"); +11 calibrates typical
    # full-height CJK to the previous bearing_y 58.
    probe = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    ImageDraw.Draw(probe).text((64, 64), ch, font=font,
                                fill=(255, 255, 255, 255), anchor="ms")
    pb = probe.getbbox()
    by = (64 - pb[1] + 11) if pb else 58
    records[ord(ch) - 0x20 + 1] = struct.pack(
        "<HHHHhhH", gx, gy, glyph.width, glyph.height, bx, by, 56)
print("missing glyphs:", missing)
new.save(f"{PKG}/font.png", optimize=True)
hdr = bytearray(mfnt[:rec_off])
struct.pack_into("<I", hdr, 0x20, len(records))
open(f"{PKG}/font.mfnt", "wb").write(bytes(hdr) + b"".join(records))
print("atlas", new.size, "records", len(records))

# verify coverage of localized text
data = open(f"{PKG}/font.mfnt", "rb").read()
cnt = struct.unpack_from("<I", data, 0x20)[0]
off = struct.unpack_from("<I", data, 0x28)[0]
def has(ch):
    i = ord(ch) - 0x20 + 1
    return 0 <= i < cnt and any(data[off + i * 14: off + (i + 1) * 14])
ui = set()
for path in [f"{PKG}/manifest.json",
             f"{ROOT}/source/native/modules/010054B01AD92000.cpp",
             f"{ROOT}/source/native/modules/uo_data.h"]:
    ui.update(open(path, encoding="utf-8").read())
ui_cjk = sorted(c for c in ui if ord(c) > 0xFF)
print("ui cjk", len(ui_cjk), "uncovered", [c for c in ui_cjk if not has(c)])
