"""Builds the static images of the Insights of the Day v3 email into docs/v3/assets/ (run on a Windows PC once;
the images are committed and served by GitHub Pages). Everything is drawn here: no stock photos.

    python v3/make_assets.py [--tagline "..."]

hero.jpg      dark cinematic header: silk light ribbon, "Insight of the Day", tagline, cream wave at the bottom
qmark.png     glass question mark for the riddle panel
n1-3.png      gold numbered badges 01, 02, 03
i-*.png       gold line icons (takeaways, footer, topic pill, masthead)
Images are drawn at 2x for sharp screens. Fonts: Sitka and Georgia (Windows).
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent.parent / "docs" / "v3" / "assets"
FONTS = Path("C:/Windows/Fonts")
NIGHT = (13, 20, 17)          # #0D1411 masthead and hero base
CREAM = (251, 246, 238)       # #FBF6EE card
PAPER = (240, 235, 226)       # #F0EBE2 outside the card
GOLD = (200, 154, 84)         # #C89A54
GOLD_LIGHT = (232, 196, 128)
PANEL = (16, 24, 21)          # #101815 riddle panel


def font(name: str, size: int, var: str | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    if var:
        f.set_variation_by_name(var)
    return f


def bezier(p0, p1, p2, p3, n=400):
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        yield (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def hero(tagline: str) -> None:
    W, H = 1200, 640
    img = Image.new("RGB", (W, H), NIGHT)
    px = img.load()
    for y in range(H):  # soft warm light from the upper right, deep green-black elsewhere
        for x in range(W):
            d = math.hypot((x - 980) / 900, (y - 120) / 520)
            g = max(0.0, 1 - d) ** 2.2
            px[x, y] = (int(NIGHT[0] + 52 * g), int(NIGHT[1] + 40 * g), int(NIGHT[2] + 26 * g))

    # silk ribbon: a centre curve with a twisting width; strands across the width catch more light at the folds
    silk = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(silk)
    centre = list(bezier((1010, -60), (1260, 170), (760, 260), (960, 600), n=600))
    N = 90
    for k in range(N):
        s = k / (N - 1) - 0.5
        pts, alphas = [], []
        for i, (cx, cy) in enumerate(centre):
            t_ = i / (len(centre) - 1)
            nx, ny = centre[min(i + 1, len(centre) - 1)][0] - centre[max(i - 1, 0)][0], centre[min(i + 1, len(centre) - 1)][1] - centre[max(i - 1, 0)][1]
            ln = math.hypot(nx, ny) or 1
            nx, ny = -ny / ln, nx / ln
            width = 150 * math.cos(2.0 * math.pi * t_ + 0.9)
            pts.append((cx + nx * s * width, cy + ny * s * width))
        fold = 1 - abs(s) * 2
        alpha = int(22 + 105 * fold ** 2 + 25 * (k % 3 == 0))
        sd.line(pts, fill=alpha, width=2)
    glow = silk.filter(ImageFilter.GaussianBlur(14))
    sheen = ImageChops.add(silk.filter(ImageFilter.GaussianBlur(1.2)), glow)
    light = Image.new("RGB", (W, H), (255, 238, 210))
    img = Image.composite(light, img, sheen.point(lambda v: min(255, int(v * 0.9))))

    # a few soft bokeh lights
    bok = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(bok)
    for (x, y, r, a) in [(1080, 80, 26, 70), (1130, 210, 16, 50), (990, 40, 12, 45), (1160, 330, 30, 35)]:
        bd.ellipse((x - r, y - r, x + r, y + r), fill=a)
    bok = bok.filter(ImageFilter.GaussianBlur(10))
    img = Image.composite(Image.new("RGB", (W, H), (255, 214, 150)), img, bok)

    d = ImageDraw.Draw(img)
    title = font("SitkaVF.ttf", 128, "Banner Bold")
    title_i = font("SitkaVF-Italic.ttf", 128, "Banner Bold Italic")
    x0, y0 = 72, 58
    d.text((x0, y0), "Insight of", font=title, fill=(246, 242, 234))
    w_the = d.textlength("the ", font=title)
    d.text((x0, y0 + 128), "the ", font=title, fill=(246, 242, 234))
    gold = Image.new("RGB", (W, H), GOLD_LIGHT)  # "Day" in a gold gradient
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((x0 + w_the, y0 + 128), "Day", font=title_i, fill=255)
    gd = ImageDraw.Draw(gold)
    for y in range(H):
        t = min(1, max(0, (y - (y0 + 150)) / 120))
        gd.line([(0, y), (W, y)], fill=(int(240 - 40 * t), int(206 - 50 * t), int(140 - 50 * t)))
    img = Image.composite(gold, img, mask)
    d = ImageDraw.Draw(img)
    d.rectangle((x0 + 6, y0 + 300, x0 + 6 + 100, y0 + 305), fill=GOLD)
    tag = font("segoeuisl.ttf", 22)
    ty = y0 + 336
    for line in tagline.split("\n"):
        x = x0 + 6
        for ch in line.upper():  # letter-spaced caps
            d.text((x, ty), ch, font=tag, fill=(214, 208, 196))
            x += d.textlength(ch, font=tag) + 6
        ty += 36

    # the cream card rising into the header with a gentle wave
    wave = Image.new("L", (W, H), 0)
    wd = ImageDraw.Draw(wave)
    top = [(x, H - 64 - 26 * math.sin(math.pi * x / W) - 34 * (x / W) ** 3) for x in range(0, W + 1, 4)]
    wd.polygon(top + [(W, H), (0, H)], fill=255)
    wave = wave.filter(ImageFilter.GaussianBlur(1.2))
    shade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade).line(top, fill=90, width=10)
    shade = shade.filter(ImageFilter.GaussianBlur(12))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, shade.point(lambda v: v // 2))
    img = Image.composite(Image.new("RGB", (W, H), CREAM), img, wave)
    img.save(OUT / "hero.jpg", quality=88, optimize=True, progressive=True)


def qmark() -> None:
    S = 240
    img = Image.new("RGB", (S, S), PANEL)
    f = font("georgiab.ttf", 210)
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).text((S / 2, S / 2 + 4), "?", font=f, fill=255, anchor="mm")
    m = m.filter(ImageFilter.GaussianBlur(0.8))
    grad = Image.new("L", (S, S), 0)  # frosted body: lighter at the top, darker at the bottom
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        gd.line([(0, y), (S, y)], fill=int(120 - 80 * y / S))
    body = ImageChops.multiply(m, grad)
    rim = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(5))).point(lambda v: v * 150 // 255)
    glow = m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 60 // 255)
    shine = Image.new("L", (S, S), 0)
    ImageDraw.Draw(shine).ellipse((60, 24, 130, 64), fill=170)
    shine = ImageChops.multiply(shine.filter(ImageFilter.GaussianBlur(12)), m)
    lum = ImageChops.add(ImageChops.add(ImageChops.add(body, rim), glow), shine)
    img = Image.composite(Image.new("RGB", (S, S), (238, 232, 220)), img, lum)
    refl = Image.new("L", (S, S), 0)  # soft warm reflection below
    ImageDraw.Draw(refl).ellipse((S / 2 - 46, S - 30, S / 2 + 46, S - 14), fill=90)
    img = Image.composite(Image.new("RGB", (S, S), (200, 154, 84)), img, refl.filter(ImageFilter.GaussianBlur(6)))
    img.save(OUT / "qmark.png", optimize=True)


def badges() -> None:
    S = 96
    f = font("georgiab.ttf", 34)
    for n in (1, 2, 3):
        img = Image.new("RGBA", (S, S), CREAM + (255,))
        g = Image.new("RGB", (S, S))
        gd = ImageDraw.Draw(g)
        for r in range(S // 2, 0, -1):  # radial gold gradient
            t = r / (S / 2)
            gd.ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r),
                       fill=(int(246 - 26 * t), int(222 - 40 * t), int(178 - 62 * t)))
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).ellipse((2, 2, S - 3, S - 3), fill=255)
        img.paste(g, (0, 0), m)
        ImageDraw.Draw(img).text((S / 2, S / 2 + 1), f"{n:02d}", font=f, fill=(40, 30, 18), anchor="mm")
        img.convert("RGB").save(OUT / f"n{n}.png", optimize=True)


def icons() -> None:
    S, w = 64, 4
    col = GOLD + (255,)

    def new():
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    out = {}
    im, d = new()  # layers
    for i, y in enumerate((14, 26, 38)):
        d.polygon([(32, y), (56, y + 10), (32, y + 20), (8, y + 10)], outline=col, width=w) if i == 0 else \
            d.line([(8, y + 10), (32, y + 20), (56, y + 10)], fill=col, width=w, joint="curve")
    out["layers"] = im
    im, d = new()  # bar chart
    for x, h in ((10, 20), (26, 32), (42, 44)):
        d.rectangle((x, 56 - h, x + 12, 56), outline=col, width=w)
    out["bars"] = im
    im, d = new()  # lightning bolt
    d.line([(38, 6), (16, 36), (32, 36), (24, 58), (48, 26), (32, 26), (38, 6)], fill=col, width=w, joint="curve")
    out["bolt"] = im
    im, d = new()  # calendar
    d.rounded_rectangle((8, 12, 56, 56), radius=6, outline=col, width=w)
    d.line([(8, 24), (56, 24)], fill=col, width=w)
    for x in (20, 44):
        d.line([(x, 6), (x, 16)], fill=col, width=w)
    for x in (18, 30, 42):
        for y in (34, 46):
            d.rectangle((x, y, x + 4, y + 4), fill=col)
    out["calendar"] = im
    im, d = new()  # link
    d.rounded_rectangle((6, 22, 36, 42), radius=10, outline=col, width=w)
    d.rounded_rectangle((28, 22, 58, 42), radius=10, outline=col, width=w)
    out["link"] = im
    im, d = new()  # clock
    d.ellipse((8, 8, 56, 56), outline=col, width=w)
    d.line([(32, 18), (32, 33), (42, 40)], fill=col, width=w, joint="curve")
    out["clock"] = im
    im, d = new()  # database
    d.ellipse((12, 8, 52, 22), outline=col, width=w)
    d.line([(12, 15), (12, 49)], fill=col, width=w)
    d.line([(52, 15), (52, 49)], fill=col, width=w)
    d.arc((12, 42, 52, 56), 0, 180, fill=col, width=w)
    d.arc((12, 25, 52, 39), 0, 180, fill=col, width=w)
    out["database"] = im
    im, d = new()  # spark (AI)
    d.polygon([(32, 6), (38, 26), (58, 32), (38, 38), (32, 58), (26, 38), (6, 32), (26, 26)], outline=col, width=w)
    out["spark"] = im
    im, d = new()  # code brackets
    d.line([(22, 16), (8, 32), (22, 48)], fill=col, width=w, joint="curve")
    d.line([(42, 16), (56, 32), (42, 48)], fill=col, width=w, joint="curve")
    d.line([(36, 12), (28, 52)], fill=col, width=w)
    out["code"] = im
    im, d = new()  # cloud
    d.arc((8, 26, 32, 50), 90, 270, fill=col, width=w)
    d.arc((16, 12, 44, 40), 180, 330, fill=col, width=w)
    d.arc((34, 22, 58, 50), 250, 90, fill=col, width=w)
    d.line([(20, 50), (46, 50)], fill=col, width=w)
    out["cloud"] = im
    im, d = new()  # shield
    d.line([(32, 6), (54, 14), (52, 36), (32, 58), (12, 36), (10, 14), (32, 6)], fill=col, width=w, joint="curve")
    out["shield"] = im
    im, d = new()  # trend line (stats)
    d.line([(8, 50), (24, 34), (36, 42), (56, 16)], fill=col, width=w, joint="curve")
    d.line([(44, 16), (56, 16), (56, 28)], fill=col, width=w)
    out["trend"] = im
    im, d = new()  # masthead bars
    for x, h in ((12, 16), (28, 28), (44, 40)):
        d.rectangle((x, 54 - h, x + 9, 54), fill=GOLD_LIGHT + (255,))
    out["logo"] = im
    for name, im in out.items():
        im.save(OUT / f"i-{name}.png", optimize=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tagline", default="A daily dose of practical tech,\ndata and AI insights for our team")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    hero(a.tagline)
    qmark()
    badges()
    icons()
    print("assets written to", OUT)
