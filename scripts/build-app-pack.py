"""App pack: the fork's details / OSD badge look, drawn as large as the sources panel allows. 4K filled, the rest outlined and colour-coded by category.
Logos in assets/app come from the fork's res/drawable/nuvio_c_logo_*.xml. Same filters as badges-colour.json (build that first).
usage: python3 -I scripts/build-app-pack.py <Geist-SemiBold.ttf>   (npm pack geist)"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pub = os.path.join(root, "public")
BASE = "https://savantguarded-nuvio-badges.vercel.app/img/"
font = ImageFont.truetype(sys.argv[1], 80)
def text(t, ink=(255, 255, 255), f=font):
    l, _, r, _ = f.getbbox(t, anchor="ls")
    im = Image.new("RGBA", (r - l + 4, 80), ink + (0,))
    ImageDraw.Draw(im).text((2 - l, 40 + round(f.size * .355)), t, font=f, fill=ink + (255,), anchor="ls")
    return im
def logo(name, h, suffix=None):
    a = Image.open(os.path.join(root, "assets/app", name + ".png")).convert("RGBA")
    a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS)
    s = text(suffix, f=ImageFont.truetype(sys.argv[1], 66)) if suffix else None
    s = s.crop((0, s.getbbox()[1], s.width, s.getbbox()[3])) if s else None
    im = Image.new("RGBA", (a.width + (s.width + 10 if s else 0), 80))
    top = (80 - h) // 2
    im.alpha_composite(a, (0, top))
    if s:
        im.alpha_composite(s, (a.width + 10, top + h - s.height))
    return im
LOGOS = {"a-dv": ("dolby_vision", 76), "a-at": ("dolby_atmos", 76), "a-dd": ("dolby_digital", 74),
         "a-dp": ("dolby_digital_plus", 74), "a-dts": ("dts", 62), "a-dtsx": ("dts", 60, ":X"),
         "a-dtsma": ("dts", 60, "HD MA"), "a-dtshd": ("dts", 60, "HD"), "gv-dts-es": ("dts", 60, "ES")}
WORDS = {"r-4k": "4K", "r-1440p": "1440p", "r-1080": "1080p", "r-720": "720p", "r-576p": "576p", "r-480p": "480p",
         "r-360p": "360p", "v-hdr10p": "HDR10+", "v-hdr10": "HDR10", "v-hdr": "HDR", "v-hlg": "HLG", "q-r": "REMUX",
         "q-b": "BLURAY", "q-w": "WEB-DL", "src-webrip": "WEBRIP", "src-hdrip": "HDRIP", "src-dvdrip": "DVD",
         "src-hdtv": "HDTV", "a-th": "TRUEHD", "a-flac": "FLAC", "v-imax-e-2": "IMAX ENH", "v-imax-2": "IMAX",
         "open-matte-edition": "OPEN MATTE", "edition-directors-cut": "DIR CUT", "edition-extended": "EXTENDED",
         "uncut-edition": "UNCUT", "edition-theatrical": "THTR"}
pack = json.load(open(os.path.join(pub, "badges-colour.json"), encoding="utf-8"))
for f in pack["filters"]:
    i = f["id"]
    filled = i == "r-4k"
    im = logo(*LOGOS[i]) if i in LOGOS else text(WORDS[i], (21, 21, 21) if filled else (255, 255, 255))
    if im.width > 452:  # only OPEN MATTE: shrink to fit the panel's width limit
        h = round(80 * 452 / im.width)
        small = Image.new("RGBA", (452, 80))
        small.alpha_composite(im.resize((452, h), Image.LANCZOS), (0, (80 - h) // 2))
        im = small
    # colour by category (content and outline together); text at 80%, logos at 92%
    c = ("#EBEBEB" if i.startswith("r-") else "#E0B862" if i == "a-dv" or i.startswith("v-h") else
         "#78BEFF" if i.startswith(("a-", "gv-")) else "#AAB0BA" if i.startswith(("q-", "src-")) else "#BEA0F0")
    k = .92 if i in LOGOS else .8
    im = im.resize((round(im.width * k), round(80 * k)), Image.LANCZOS)
    pad = Image.new("RGBA", (im.width, 80))
    pad.alpha_composite(im, (0, (80 - im.height) // 2))
    im = pad
    if not filled:
        a = im.getchannel("A")
        im = Image.new("RGBA", im.size, c)
        im.putalpha(a)
    w = max(im.width + 8, 196 if i.startswith("r-") else 0)
    if w > 460:
        raise SystemExit(f"{i} too wide: {w}")
    out = Image.new("RGBA", (w, 80))
    out.alpha_composite(im, ((w - im.width) // 2, 0))
    name = f"app-v2-{i}.png"
    out.save(os.path.join(pub, "img", name), optimize=True)
    f.update(imageURL=BASE + name, textColor="#FFFFFF",
             tagStyle="filled" if filled else "filled and bordered",
             tagColor="#EBEBEB" if filled else "#00000000",
             borderColor=c)
json.dump(pack, open(os.path.join(pub, "badges-app.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(pack["filters"]), "filters")
