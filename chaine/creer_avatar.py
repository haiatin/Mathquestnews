"""Photo de profil de la chaîne (1080x1080) : l'enfant de la maquette, de dos, avant la gloire. Variante : les bras au ciel."""
import pathlib
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ICI = pathlib.Path(__file__).parent; PHOTOS = ICI.parent / "films/messi-le-doigt-vers-le-ciel/assets/photos"
JAUNE = (255, 196, 46)


def avatar(photo, cx, cy, cote, nom, lumiere):
    im = Image.open(PHOTOS / f"{photo}.jpg").convert("RGB").crop((cx - cote // 2, cy - cote // 2, cx + cote - cote // 2, cy + cote - cote // 2)).resize((1080, 1080), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(lumiere)).enhance(1.12)
    halo = Image.new("L", (1080, 1080), 90); ImageDraw.Draw(halo).ellipse((170, 130, 910, 950), fill=255)      # le tour s'assombrit, le personnage ressort
    im = Image.composite(im, Image.new("RGB", im.size, (6, 10, 16)), halo.filter(ImageFilter.GaussianBlur(120)))
    ImageDraw.Draw(im).ellipse((14, 14, 1066, 1066), outline=JAUNE, width=26); im.save(ICI / nom, quality=94)


avatar("banc", 1700, 1050, 560, "avatar.jpg", 1.25)
avatar("ciel", 1360, 960, 760, "avatar_b.jpg", 1.2)
