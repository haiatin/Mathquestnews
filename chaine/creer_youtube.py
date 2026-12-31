"""Images de la chaîne YouTube, faites avec les maquettes des films : youtube/banniere.jpg (2560x1440) et youtube/filigrane.png (300x300).
Le téléphone ne montre que le centre de la bannière (1544x423), l'ordinateur une bande (2560x423), la télévision tout : le titre reste au centre."""
import math, pathlib
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
ICI = pathlib.Path(__file__).resolve().parent; F = ICI.parent / "films"; O = ICI / "youtube"; O.mkdir(exist_ok=True); POLICE = F / "messi-le-doigt-vers-le-ciel/fonts/cond.ttf"
JAUNE, CREME, NUIT = (255, 200, 60), (245, 238, 224), (9, 13, 20); W, H, ZW, ZH = 2560, 1440, 1544, 423
D, M = (lambda n: F / f"djokovic-le-mur/assets/photos/{n}.jpg"), (lambda n: F / f"messi-le-doigt-vers-le-ciel/assets/photos/{n}.jpg")


def scene(p, w, h, cadre=None, lum=1.0):
    im = Image.open(p).convert("RGB"); a, b = im.size
    if cadre: cx, cy, k = cadre; hh = b * k; ww = hh * w / h; im = im.crop((int(cx * a - ww / 2), int(cy * b - hh / 2), int(cx * a + ww / 2), int(cy * b + hh / 2)))
    return ImageEnhance.Brightness(im.resize((w, h), Image.LANCZOS)).enhance(lum)


def banniere():
    im = Image.new("RGB", (W, H), NUIT); e, bw, y0 = 12, 752, (H - ZH) // 2; TITRE = 1010
    rangs = [(-2, [M("ocean"), D("piscine"), M("vide"), D("etreinte")]), (-1, [D("tele"), M("mamie"), D("stade"), M("classe")]), (1, [M("penalty"), D("mur"), M("terrain"), D("fond")]), (2, [D("lecon"), M("deux"), D("entree"), M("jongle")])]
    for r, ph in rangs:                                        # le mur : visible en entier sur une télévision
        for i, p in enumerate(ph): im.paste(scene(p, bw, ZH, lum=.62), (int(i * (bw + e) - (bw / 2 if r % 2 else 230)), y0 + r * (ZH + e)))
    g = (W - TITRE) // 2                                        # la rangée du milieu : la coupe en papier de l'enfant, le titre, la vraie coupe
    im.paste(scene(D("miroir"), g - e, ZH, (.378, .47, .74), 1.15), (0, y0)); im.paste(scene(D("coupe_or"), g - e, ZH, (.694, .53, .60), 1.1), (W - g + e, y0))
    d = ImageDraw.Draw(im); d.rectangle((g, y0, W - g - 1, y0 + ZH - 1), fill=NUIT); d.rectangle((g, y0, W - g - 1, y0 + 7), fill=JAUNE); d.rectangle((g, y0 + ZH - 8, W - g - 1, y0 + ZH - 1), fill=JAUNE)
    t = lambda s, y, k, c: d.text((W / 2, y), s, c, font=ImageFont.truetype(str(POLICE), k), anchor="mm")
    t("AVANT", y0 + 88, 118, CREME); t("LA GLOIRE", y0 + 226, 222, JAUNE); t("L'HISTOIRE VRAIE DES LÉGENDES DU SPORT", y0 + 363, 62, CREME)
    im.save(O / "banniere.jpg", quality=92, subsampling=0); ap = Image.new("RGB", (W, H + 2 * ZH + 80), (90, 90, 90)); ap.paste(im, (0, 0)); ap.paste(im.crop((0, y0, W, y0 + ZH)), (0, H + 40)); ap.paste(im.crop(((W - ZW) // 2, y0, (W + ZW) // 2, y0 + ZH)), ((W - ZW) // 2, H + ZH + 80)); return ap


def filigrane():
    k = 1200; im = Image.new("RGBA", (k, k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((20, 20, k - 20, k - 20), fill=NUIT + (255,), outline=JAUNE + (255,), width=70); r = 400
    d.polygon([(k / 2 + (r if j % 2 == 0 else r * .42) * math.sin(j * math.pi / 5), k / 2 + 25 - (r if j % 2 == 0 else r * .42) * math.cos(j * math.pi / 5)) for j in range(10)], fill=JAUNE + (255,)); im.resize((300, 300), Image.LANCZOS).save(O / "filigrane.png")


if __name__ == "__main__":
    import sys
    ap = banniere(); filigrane()
    if len(sys.argv) > 1: ap.resize((1280, round(ap.height / 2)), Image.LANCZOS).save(sys.argv[1], quality=88)      # aperçu : télévision, ordinateur, téléphone
    print({p.name: (Image.open(p).size, f"{p.stat().st_size / 1e6:.2f} Mo") for p in sorted(O.iterdir()) if p.suffix in (".jpg", ".png")})
