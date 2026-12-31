#!/usr/bin/env python3
"""Append CJK glyphs to official MFNT atlas (Latin records untouched)."""
import struct,sys
from PIL import Image,ImageDraw,ImageFont
pkg="packages/UnicornOverlord/dualscreen"
mfnt=open(f"{pkg}/font.mfnt","rb").read()
line_h=struct.unpack_from("<I",mfnt,0x1c)[0]; count=struct.unpack_from("<I",mfnt,0x20)[0]; rec_off=struct.unpack_from("<I",mfnt,0x28)[0]
records=[mfnt[rec_off+i*14:rec_off+(i+1)*14] for i in range(count)]
atlas=Image.open(f"{pkg}/font.png").convert("RGBA")
# charset from CN text extracts
chars=set()
for name,lim in [("UcCharaList.fms",256),("UcClassList.fms",80),("UcQuestList.fms",188)]:
    for line in open(f"/opt/peanuts-work/unicorn/cn-text/{name}.txt"):
        if "\t" not in line: continue
        i,s=line.rstrip("\n").split("\t",1)
        if i.isdigit() and int(i)<lim: chars.update(s)
for line in open("/opt/peanuts-work/unicorn/cn-text/UcSysMsg.fms.txt"):
    if "\t" not in line: continue
    i,s=line.rstrip("\n").split("\t",1)
    if i.isdigit() and int(i) in list(range(1215,1220))+[1227]: chars.update(s)
chars={c for c in chars if ord(c)>0xFF}
# common CJK for safety (names of towns etc may appear via quest titles only; add GB2312 level1? keep size sane: add all chars from quest/chara/class only + punct)
chars.update("，。、·：；？！（）《》「」『』—…％")
maxcp=max(ord(c) for c in chars)
print("cjk chars",len(chars),"maxcp",hex(maxcp))
CELL=64; COLS=atlas.width//CELL
rows=(len(chars)+COLS-1)//COLS
new_h=atlas.height+rows*CELL
new=Image.new("RGBA",(atlas.width,new_h),(0,0,0,0)); new.paste(atlas,(0,0))
draw=ImageDraw.Draw(new)
font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",54,index=2)
# index: SC is usually 2 in NotoSansCJK ttc (JP,KR,SC,TC,HK?) verify by rendering; fallback any CJK face ok
need=maxcp-0x20+2
while len(records)<need: records.append(b"\0"*14)
for idx,ch in enumerate(sorted(chars)):
    cx=(idx%COLS)*CELL; cy=atlas.height+(idx//COLS)*CELL
    # render white glyph; bbox
    tmp=Image.new("RGBA",(CELL,CELL),(0,0,0,0)); td=ImageDraw.Draw(tmp)
    td.text((CELL//2,CELL//2),ch,font=font,fill=(255,255,255,255),anchor="mm")
    bbox=tmp.getbbox()
    if not bbox: continue
    glyph=tmp.crop(bbox)
    gx=cx+(CELL-glyph.width)//2; gy=cy+(CELL-glyph.height)//2
    new.paste(glyph,(gx,gy),glyph)
    # record: x,y,w,h,bearing_x,bearing_y,advance ; advance 56.
    # bearing_y = baseline-to-ink-top, measured per glyph (anchor "ms",
    # +11 calibrates full-height CJK to 58); fixed 58 floats short glyphs high.
    bx=(56-glyph.width)//2
    probe=Image.new("RGBA",(128,128),(0,0,0,0))
    ImageDraw.Draw(probe).text((64,64),ch,font=font,fill=(255,255,255,255),anchor="ms")
    pb=probe.getbbox(); by=(64-pb[1]+11) if pb else 58
    rec=struct.pack("<HHHHhhH",gx,gy,glyph.width,glyph.height,bx,by,56)
    records[ord(ch)-0x20+1]=rec
new.save(f"{pkg}/font.png",optimize=True)
hdr=bytearray(mfnt[:rec_off])
struct.pack_into("<I",hdr,0x20,len(records))
open(f"{pkg}/font.mfnt","wb").write(bytes(hdr)+b"".join(records))
print("atlas",new.size,"records",len(records))
