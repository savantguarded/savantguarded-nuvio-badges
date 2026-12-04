"""App White pack: badges-app.json in white, ordered resolution, source, visual, sound, extras. Run after build-app-pack.py.
usage: python3 -I scripts/build-app-white-pack.py"""
import ast, json, os, re
from PIL import Image, ImageDraw, ImageFont
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = os.path.join(root, "public")
BASE = "https://savantguarded-nuvio-badges.vercel.app/img/"
pack = json.load(open(os.path.join(pub, "badges-app.json"), encoding="utf-8"))
pack["filters"] = [f for f in pack["filters"] if f["id"] != "edition-theatrical"]
# words in Figtree Bold; IMAX, IMAX Enhanced and DTS:X as logos (art from assets/colour, in white)
src = open(os.path.join(root, "scripts/build-app-pack.py"), encoding="utf-8").read()
WORDS = ast.literal_eval(re.search(r"WORDS = (\{.*?\})", src, re.S).group(1))
LOGOS = {"v-imax-2": 44, "v-imax-e-2": 68, "a-dtsx": 56}
# optical balance: final ink height (px of 80) for solid logos
HEIGHTS = {"a-dd": 60, "a-dp": 60, "a-dts": 48, "a-dtsx": 48, "v-imax-2": 46, "v-imax-e-2": 62}
def rescale(im, h):
    c = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    c = c.resize((round(c.width * h / c.height), h), Image.LANCZOS)
    out = Image.new("RGBA", (c.width + 8, 80), (255, 255, 255, 0))
    out.alpha_composite(c, (4, (80 - h) // 2))
    return out
font = ImageFont.truetype(os.path.join(root, "assets/app/figtree.ttf"), 64)
font.set_variation_by_axes([700 if a.get("name") in (b"Weight", b"wght") else a["default"] for a in font.get_variation_axes()])
def shrink(im):
    im = im.resize((round(im.width * .8), 64), Image.LANCZOS)
    out = Image.new("RGBA", (im.width, 80), (255, 255, 255, 0))
    out.alpha_composite(im, (0, 8))
    return out
def word(t, ink):
    l, _, r, _ = font.getbbox(t, anchor="ls")
    im = Image.new("RGBA", (r - l + 8, 80), ink + (0,))
    ImageDraw.Draw(im).text((4 - l, 63), t, font=font, fill=ink + (255,), anchor="ls")
    return shrink(im)
def logo(i, h):
    a = Image.open(os.path.join(root, "assets/colour", i + ".png")).convert("RGBA").getchannel("A")
    a = a.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
    a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS)
    mask = Image.new("L", (a.width + 8, 80))
    mask.paste(a, (4, (80 - h) // 2))
    im = Image.new("RGBA", mask.size, "#FFFFFF")
    im.putalpha(mask)
    return shrink(im)
DTS = {"a-dtsma": "HD MA", "a-dtshd": "HD", "gv-dts-es": "ES"}
def dts(suffix):
    a = Image.open(os.path.join(root, "assets/app/dts.png")).convert("RGBA")
    a = a.resize((round(a.width * 60 / a.height), 60), Image.LANCZOS)
    fs = font.font_variant(size=66)
    fs.set_variation_by_axes([700 if x.get("name") in (b"Weight", b"wght") else x["default"] for x in fs.get_variation_axes()])
    l, _, r, _ = fs.getbbox(suffix, anchor="ls")
    im = Image.new("RGBA", (a.width + 18 + r - l, 80), (255, 255, 255, 0))
    im.alpha_composite(a, (4, 10))
    ImageDraw.Draw(im).text((a.width + 14 - l, 70), suffix, font=fs, fill="#FFFFFF", anchor="ls")
    return shrink(im)
for f in pack["filters"]:
    i = f["id"]
    im = Image.open(os.path.join(pub, "img", f"app-v2-{i}.png")).convert("RGBA")
    filled = i == "r-4k"
    if not filled:  # everything white
        a = im.getchannel("A")
        im = Image.new("RGBA", im.size, "#FFFFFF")
        im.putalpha(a)
    if i in DTS:
        im = dts(DTS[i])
    elif i in LOGOS:
        im = logo(i, LOGOS[i])
    elif i in WORDS:
        im = word(WORDS[i], (21, 21, 21) if filled else (255, 255, 255))
        if i.startswith("r-") and im.width < 170:
            wide = Image.new("RGBA", (170, 80), (255, 255, 255, 0))
            wide.alpha_composite(im, ((170 - im.width) // 2, 0))
            im = wide
    if i in HEIGHTS:
        im = rescale(im, HEIGHTS[i])
    assert im.width <= 460, (i, im.width)
    if filled:  # narrowest the panel allows (34dp slot = 170 px)
        x = (im.width - 170) // 2
        im = im.crop((x, 0, x + 170, 80))
    # two accents: gold for REMUX, dim red for weak sources
    accent = "#E8BE5A" if i == "q-r" else "#D66864" if i in ("src-hdrip", "r-360p", "r-480p") else None
    if accent:
        a = im.getchannel("A")
        im = Image.new("RGBA", im.size, accent)
        im.putalpha(a)
    name = f"appwhite-v6-{i}.png"
    im.save(os.path.join(pub, "img", name), optimize=True)
    f.update(imageURL=BASE + name, borderColor="#EBEBEB" if filled else accent or "#93969A")
ORDER = ["gr", "gq", "gv", "ga", "imax", "gst"]
pack["groups"].sort(key=lambda g: ORDER.index(g["id"]))
pack["filters"].sort(key=lambda f: ORDER.index(f["groupId"]))
json.dump(pack, open(os.path.join(pub, "badges-app-white.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for g in ORDER:
    print(g, [f["id"] for f in pack["filters"] if f["groupId"] == g])
