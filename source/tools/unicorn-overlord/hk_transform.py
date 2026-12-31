#!/usr/bin/env python3
"""HK adaptation: default canvas 1280x960 (4:3), canvas_alt 1240x1080 narrow (Thor 8:7).
Original rects become rect_alt; scaled rects are the default. English UI unchanged."""
import json,os,sys
SX,SY=1280/1240,960/1080
def sx(v): return int(round(v*SX))
def sy(v): return int(round(v*SY))
def walk(o):
    if isinstance(o,dict):
        if isinstance(o.get("rect"),list) and len(o["rect"])==4:
            x,y,w,h=o["rect"]
            o["rect_alt"]=[x,y,w,h]
            o["rect"]=[sx(x),sy(y),max(1,sx(w)),max(1,sy(h))]
        if isinstance(o.get("wrap_width"),(int,float)):
            o["wrap_width_alt"]=o["wrap_width"]
            o["wrap_width"]=sx(o["wrap_width"])
        if isinstance(o.get("text_center_h"),(int,float)):
            o["text_center_h"]=sy(o["text_center_h"])
        if isinstance(o.get("bar_h"),(int,float)):
            o["bar_h"]=max(1,sy(o["bar_h"]))
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
pkg=sys.argv[1] if len(sys.argv)>1 else "packages/UnicornOverlord"
mp=os.path.join(pkg,"dualscreen/manifest.json")
m=json.load(open(mp))
walk(m)
m["title_id"]="010054B01AD92000"
m["canvas"]=[1280,960]
m["canvas_alt"]={"w":1240,"h":1080,"when":"narrow"}
m["min_runtime"]=25
HK_BUILD="9C3116F0333EA157526612D17354B3755737C4F2000000000000000000000000"
m["module"]["build_ids"]=[HK_BUILD]
m["data_files"]={"9C3116F0333EA157":"9C3116F0333EA157.json"}
# reorder: canvas_alt right after canvas
out={}
for k,v in m.items():
    out[k]=v
    if k=="canvas": out["canvas_alt"]=m["canvas_alt"]
del out["canvas_alt"]; 
final={}
for k,v in m.items():
    if k=="canvas_alt": continue
    final[k]=v
    if k=="canvas": final["canvas_alt"]=m["canvas_alt"]
open(mp,"w").write(json.dumps(final,ensure_ascii=False,separators=(",",":")))
# data file
old=os.path.join(pkg,"dualscreen/C841FFE2717FF03A.json")
new=os.path.join(pkg,"dualscreen/9C3116F0333EA157.json")
if os.path.exists(old):
    d=json.load(open(old)); d["build_id"]=HK_BUILD
    open(new,"w").write(json.dumps(d,indent=1)+"\n"); os.remove(old)
# package.json
pp=os.path.join(pkg,"package.json"); p=json.load(open(pp))
p["title_id"]="010054B01AD92000"; p["version"]="1.0.1"; p["min_runtime"]=25
p["module"]["build_ids"]=[HK_BUILD]
open(pp,"w").write(json.dumps(p,indent=1)+"\n")
print("transformed",mp)
