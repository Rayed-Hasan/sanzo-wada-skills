#!/usr/bin/env python3
"""Builds references/palettes.json from raw.txt (n:Name hex;Name hex;...)."""
import colorsys, json, os, sys, itertools

def rgb(h):
    h=h.lstrip("#"); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def lum(h):
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    r,g,b=map(f,rgb(h)); return 0.2126*r+0.7152*g+0.0722*b
def contrast(a,b):
    la,lb=sorted((lum(a),lum(b)),reverse=True); return round((la+0.05)/(lb+0.05),2)
def hls(h):
    r,g,b=rgb(h); hh,l,s=colorsys.rgb_to_hls(r,g,b); return hh*360,l,s
def grade(c): return "AAA" if c>=7 else "AA" if c>=4.5 else "AA-large" if c>=3 else "fail"

def temperature(h):
    hue,l,s=hls(h)
    if s<0.12: return "neutral"
    if hue<70 or hue>=330: return "warm"
    if 70<=hue<165: return "green"
    if 165<=hue<260: return "cool"
    return "cool"  # violets lean cool

def analyze(colors):
    hexes=[c["hex"] for c in colors]
    L=[hls(x) for x in hexes]
    avg_l=sum(l for _,l,_ in L)/len(L); avg_s=sum(s for *_,s in L)/len(L)
    temps=[temperature(x) for x in hexes]
    warm=temps.count("warm"); cool=temps.count("cool")
    temp="warm" if warm>cool else "cool" if cool>warm else "balanced"
    if warm and cool and abs(warm-cool)==0: temp="balanced"
    ls=[l for _,l,_ in L]; spread=max(ls)-min(ls)
    tone="light" if avg_l>0.60 else "dark" if avg_l<0.45 else "mid"
    sat="vivid" if avg_s>0.7 else "muted" if avg_s<0.4 else "moderate"
    hues=[h for h,l,s in L if s>=0.12]
    return dict(temperature=temp,tone=tone,saturation=sat,
                lightness_spread=round(spread,2),avg_lightness=round(avg_l,2)), L

def moods(a,hexes):
    m=set()
    t,tone,sat,sp=a["temperature"],a["tone"],a["saturation"],a["lightness_spread"]
    if t=="warm" and sat=="vivid": m|={"energetic","bold","playful"}
    if t=="warm" and sat!="vivid": m|={"cozy","earthy","inviting"}
    if t=="cool" and sp>0.5: m|={"trustworthy","professional","calm"}
    if t=="cool" and sp<=0.5: m|={"serene","modern"}
    if tone=="light": m|={"soft","airy","gentle"}
    if tone=="dark": m|={"elegant","serious","dramatic"}
    if sat=="muted": m|={"sophisticated","vintage","natural"}
    if sat=="vivid" and sp>0.6: m|={"high-impact","retro-pop"}
    if t=="balanced": m|={"harmonious","versatile"}
    return sorted(m)

USES=[("trustworthy","fintech, SaaS, healthcare, B2B dashboards"),
 ("professional","corporate sites, consulting, documentation"),
 ("calm","wellness, meditation, mental-health, reading apps"),
 ("serene","spa, travel, journaling, minimal portfolios"),
 ("cozy","cafes, bakeries, home goods, hospitality"),
 ("earthy","organic food, outdoor, sustainability, crafts"),
 ("energetic","fitness, food delivery, events, youth brands"),
 ("playful","kids, games, creative tools, social apps"),
 ("elegant","luxury, fashion, editorial, galleries"),
 ("dramatic","entertainment, music, portfolios, landing heroes"),
 ("soft","beauty, lifestyle, baby/family, floral, weddings"),
 ("vintage","heritage brands, publishing, restaurants, print-style sites"),
 ("high-impact","posters, promos, hero banners, retro/pop brands")]

def roles(colors):
    hexes=[c["hex"] for c in colors]
    # light theme: lightest as bg; dark theme: darkest as bg
    def theme(bg):
        others=[h for h in hexes if h!=bg]
        text=max(others,key=lambda h:contrast(bg,h))
        rest=[h for h in others if h!=text]
        def chroma(h): hh,l,s=hls(h); return s*(1-abs(2*l-1))
        accent=max(rest,key=chroma) if rest else None
        sec=[h for h in rest if h!=accent]
        return {"background":bg,"text":text,"accent":accent,
                "secondary":sec[0] if sec else None,
                "text_contrast":contrast(bg,text),"text_grade":grade(contrast(bg,text)),
                "accent_contrast":contrast(bg,accent) if accent else None,"accent_grade":grade(contrast(bg,accent)) if accent else None}
    light=max(hexes,key=lum); dark=min(hexes,key=lum)
    return {"light_theme":theme(light),"dark_theme":theme(dark)}

out=[]
src_path=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),"raw.txt")
with open(src_path,encoding="utf-8") as fh:
    for line in fh:
        n,rest=line.strip().split(":",1)
        colors=[]
        for part in rest.split(";"):
            name,hx=part.rsplit(" ",1); colors.append({"name":name.strip(),"hex":"#"+hx.lower()})
        a,_=analyze(colors); hexes=[c["hex"][1:] for c in colors]
        md=moods(a,hexes)
        pairs=[{"a":colors[i]["hex"],"b":colors[j]["hex"],"ratio":contrast(hexes[i],hexes[j]),
                "grade":grade(contrast(hexes[i],hexes[j]))}
               for i,j in itertools.combinations(range(len(colors)),2)]
        uses=[u for k,u in USES if k in md][:3]
        out.append({"id":int(n),"size":len(colors),"colors":colors,**a,"moods":md,
                    "suggested_for":uses,"roles":roles(colors),"pairs":pairs})

out_path=os.path.join(os.path.dirname(__file__),"..","references","palettes.json")
with open(out_path,"w",encoding="utf-8") as fh:
    json.dump({"source":"Sanzo Wada, A Dictionary of Color Combinations (1933-34); hex values via https://colors.elwyn.co",
               "count":len(out),"palettes":out},fh,indent=1)
print(len(out),"palettes")
