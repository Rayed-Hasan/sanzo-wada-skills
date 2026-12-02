#!/usr/bin/env python3
"""Search the Sanzo Wada palettes without loading the full JSON.
Examples:
  find_palette.py --mood calm --temperature cool --limit 5
  find_palette.py --use fintech --size 3 --accessible
  find_palette.py --id 114
  find_palette.py --contains "#007190"
"""
import argparse, json, os
p=argparse.ArgumentParser()
p.add_argument("--mood"); p.add_argument("--use"); p.add_argument("--id",type=int)
p.add_argument("--temperature",choices=["warm","cool","balanced"])
p.add_argument("--tone",choices=["light","mid","dark"])
p.add_argument("--saturation",choices=["muted","moderate","vivid"])
p.add_argument("--size",type=int,choices=[2,3,4])
p.add_argument("--theme",choices=["light","dark"],default="light")
p.add_argument("--accessible",action="store_true",help="body text >= 4.5:1")
p.add_argument("--contains"); p.add_argument("--limit",type=int,default=5)
a=p.parse_args()
f=os.path.join(os.path.dirname(__file__),"..","references","palettes.json")
with open(f,encoding="utf-8") as fh:
    P=json.load(fh)["palettes"]
needle=None
if a.contains:
    needle=a.contains.lower() if a.contains.startswith("#") else "#"+a.contains.lower()
def ok(x):
    r=x["roles"][a.theme+"_theme"]
    return ((a.id is None or x["id"]==a.id)
     and (not a.mood or a.mood.lower() in x["moods"])
     and (not a.use or any(a.use.lower() in u.lower() for u in x["suggested_for"]))
     and (not a.temperature or x["temperature"]==a.temperature)
     and (not a.tone or x["tone"]==a.tone)
     and (not a.saturation or x["saturation"]==a.saturation)
     and (not a.size or x["size"]==a.size)
     and (not a.accessible or r["text_grade"] in("AA","AAA"))
     and (not needle or needle in [c["hex"] for c in x["colors"]]))
res=[x for x in P if ok(x)]
print(f"{len(res)} match(es)")
for x in res[:a.limit]:
    r=x["roles"][a.theme+"_theme"]
    accent=f"accent {r['accent']} ({r['accent_contrast']}:1 {r['accent_grade']})" if r['accent'] else "accent -"
    print(f"\n#{x['id']}  {x['temperature']}/{x['tone']}/{x['saturation']}  moods: {', '.join(x['moods'])}")
    print("  colors:", " | ".join(f"{c['name']} {c['hex']}" for c in x["colors"]))
    print(f"  {a.theme} theme -> bg {r['background']}  text {r['text']} ({r['text_contrast']}:1 {r['text_grade']})  {accent}  secondary {r['secondary']}")
    print("  for:", "; ".join(x["suggested_for"]))
