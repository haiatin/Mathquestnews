"""Trois miniatures à tester (1920x1080) : miniature.jpg, miniature_b.jpg (même vraie photo du geste) et miniature_c.jpg (la maquette)."""
import pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = pathlib.Path(__file__).resolve().parent
f = H / "fonts/cond.ttf"


def miniature(nom, photo, textes, zoom=None):
    im = Image.open(H / "assets/photos" / photo).convert("RGB"); w, h = im.size
    im = im.crop((0, h - round(w * 9 / 16), w, h) if "geste" in photo else (0, 0, w, round(w * 9 / 16)) if zoom is None else zoom).resize((1920, 1080), Image.LANCZOS)
    voile = Image.new("L", (1920, 1080), 0); d = ImageDraw.Draw(voile)
    for x in range(960, 1920): d.line([(x, 0), (x, 1080)], fill=int(150 * min(1, (x - 960) / 500)))
    im = Image.composite(Image.new("RGB", im.size, (6, 10, 24)), im, voile)
    ombre = Image.new("L", im.size, 0); o = ImageDraw.Draw(ombre); t = ImageDraw.Draw(im)
    L = [(s, x, y, k, (245, 238, 224) if c else (255, 200, 60)) for s, x, y, k, c in textes]
    for s, x, y, k, _ in L: o.text((x + 6, y + 8), s, 230, font=ImageFont.truetype(str(f), k), anchor="mm")
    im.paste((0, 0, 0), mask=ombre.filter(ImageFilter.GaussianBlur(14))); t = ImageDraw.Draw(im)
    for s, x, y, k, c in L: t.text((x, y), s, c, font=ImageFont.truetype(str(f), k), anchor="mm")
    if "geste" in photo: t.text((1890, 1056), "PHOTO KIRILL VENEDIKTOV (SOCCER.RU) · CC BY-SA 3.0", (225, 220, 210), font=ImageFont.truetype(str(f), 26), anchor="rm")
    im.save(H / nom, quality=92)


miniature("miniature.jpg", "reelles/geste.jpg", [("CE GESTE", 1445, 215, 210, 1), ("EST POUR", 1445, 425, 210, 1), ("MAMIE", 1445, 690, 380, 0)])
miniature("miniature_b.jpg", "reelles/geste.jpg", [("À QUI", 1450, 300, 330, 1), ("PARLE-T-IL ?", 1435, 640, 232, 0)])
miniature("miniature_c.jpg", "terrain.jpg", [("2 MOTS", 1510, 250, 285, 0), ("ONT TOUT", 1480, 500, 200, 1), ("CHANGÉ", 1480, 700, 200, 1)], zoom=(700, 390, 2500, 1402))
