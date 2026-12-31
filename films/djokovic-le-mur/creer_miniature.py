"""Deux miniatures à tester (1920x1080) : miniature.jpg (la maquette du court bombardé) et miniature_b.jpg (une vraie photo). Crédits : descriptions/film.txt."""
import pathlib
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
H = pathlib.Path(__file__).resolve().parent; f = H / "fonts/cond.ttf"; CREME, JAUNE = (245, 238, 224), (255, 200, 60)


def miniature(nom, photo, cadre, textes, cote, lum=1.0):
    im = Image.open(H / "assets/photos" / photo).convert("RGB"); a, b = im.size; cx, cy, k = cadre; h = b * k; w = h * 16 / 9; x0, y0 = min(max(0, cx * a - w / 2), a - w), min(max(0, cy * b - h / 2), b - h)
    im = ImageEnhance.Brightness(im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1920, 1080), Image.LANCZOS)).enhance(lum); voile = Image.new("L", (1920, 1080), 0); d = ImageDraw.Draw(voile)
    for x in range(1920): u = (x - 860) / 500 if cote == "droite" else (1060 - x) / 500; d.line([(x, 0), (x, 1080)], fill=int(185 * min(1, max(0, u))))
    im = Image.composite(Image.new("RGB", im.size, (6, 10, 20)), im, voile); ombre = Image.new("L", im.size, 0); o = ImageDraw.Draw(ombre)
    for s, x, y, k, c in textes: o.text((x + 6, y + 8), s, 240, font=ImageFont.truetype(str(f), k), anchor="mm")
    im.paste((0, 0, 0), mask=ombre.filter(ImageFilter.GaussianBlur(14))); t = ImageDraw.Draw(im)
    for s, x, y, k, c in textes: t.text((x, y), s, c, font=ImageFont.truetype(str(f), k), anchor="mm")
    im.save(H / nom, quality=92)


miniature("miniature.jpg", "entree.jpg", (.63, .68, .60), [("11 ANS.", 1400, 330, 400, JAUNE), ("IL JOUE ICI.", 1400, 690, 300, CREME)], "droite", 1.3)
miniature("miniature_b.jpg", "reelles/or_paris.jpg", (.40, .4, .8), [("SON", 450, 225, 210, CREME), ("PARTENAIRE :", 450, 435, 210, CREME), ("UN MUR", 450, 730, 360, JAUNE)], "gauche")
