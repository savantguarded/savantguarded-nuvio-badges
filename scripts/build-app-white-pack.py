"""App White pack: badges-app.json in white, ordered resolution, source, visual, sound, extras. Run after build-app-pack.py.
usage: python3 -I scripts/build-app-white-pack.py"""
import json, os
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = os.path.join(root, "public")
BASE = "https://savantguarded-nuvio-badges.vercel.app/img/"
pack = json.load(open(os.path.join(pub, "badges-app.json"), encoding="utf-8"))
pack["filters"] = [f for f in pack["filters"] if f["id"] != "edition-theatrical"]
for f in pack["filters"]:
    i = f["id"]
    im = Image.open(os.path.join(pub, "img", f"app-v2-{i}.png")).convert("RGBA")
    filled = i == "r-4k"
    if not filled:
        a = im.getchannel("A")
        im = Image.new("RGBA", im.size, "#FFFFFF")
        im.putalpha(a)
    if filled:  # narrowest the panel allows (34dp slot = 170 px)
        x = (im.width - 170) // 2
        im = im.crop((x, 0, x + 170, 80))
    name = f"appwhite-v2-{i}.png"
    im.save(os.path.join(pub, "img", name), optimize=True)
    f.update(imageURL=BASE + name, borderColor="#EBEBEB" if filled else "#93969A")
ORDER = ["gr", "gq", "gv", "ga", "imax", "gst"]
pack["groups"].sort(key=lambda g: ORDER.index(g["id"]))
pack["filters"].sort(key=lambda f: ORDER.index(f["groupId"]))
json.dump(pack, open(os.path.join(pub, "badges-app-white.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for g in ORDER:
    print(g, [f["id"] for f in pack["filters"] if f["groupId"] == g])
