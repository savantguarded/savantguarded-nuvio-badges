"""Vishal pack: the mono pack's rules with logos from "Vishal Custom Badges", combos split into singles.
Source art (trimmed) lives in assets/vishal/<filter id>.png; DVD is from Wikimedia Commons (File:DVD_logo.svg).
Every logo has the same visible height. usage: python3 -I scripts/build-vishal-pack.py"""
import json, os, re
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = os.path.join(root, "public")
BASE = "https://savantguarded-nuvio-badges.vercel.app/img/"
H, GLYPH, PAD, MAX_W = 80, 70, 4, 460
src = open(os.path.join(root, "scripts/build-official-pack.py"), encoding="utf-8").read()
# reuse the tested combo-splitting rules
ns = {"sys": __import__("sys")}
exec(src[src.index("def mk(bits)"):src.index("SPLIT_COMBOS = False")], ns)
exec(src[src.index("COMBOS = ["):src.index("if SPLIT_COMBOS:")], ns)
split = src[src.index("if SPLIT_COMBOS:"):src.index("# Text badges for the filters")]
ns["pack"] = json.load(open(os.path.join(pub, "badges-mono.json"), encoding="utf-8"))
ns["SPLIT_COMBOS"] = True
exec(split, ns)
pack = ns["pack"]
DROP = {"gq-scr", "seadex-release", "regraded-release", "uncensored-edition", "black-and-white", "true-hue-edition"}
pack["filters"] = [f for f in pack["filters"] if f["id"] not in DROP]
widest = 0
for f in pack["filters"]:
    im = Image.open(os.path.join(root, "assets/vishal", f["id"] + ".png")).convert("RGBA")
    w = round(im.width * GLYPH / im.height)
    if w + 2 * PAD > MAX_W:
        raise SystemExit(f"{f['id']} too wide: {w}")
    widest = max(widest, w + 2 * PAD)
    out = Image.new("RGBA", (w + 2 * PAD, H))
    out.alpha_composite(im.resize((w, GLYPH), Image.LANCZOS), (PAD, (H - GLYPH) // 2))
    name = f"vishal-v2-{f['id']}.png"
    out.save(os.path.join(pub, "img", name), optimize=True)
    f.update(imageURL=BASE + name, tagStyle="filled and bordered", tagColor="#00000000",
             borderColor="#00000000", textColor="#00000000")
ORDER = ["gr", "gv", "gq", "ga", "imax", "gst"]
pack["groups"].sort(key=lambda g: ORDER.index(g["id"]))
pack["filters"].sort(key=lambda f: ORDER.index(f["groupId"]))
json.dump(pack, open(os.path.join(pub, "badges-vishal.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(pack["filters"]), "filters, widest", widest)
