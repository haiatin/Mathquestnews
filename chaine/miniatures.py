#!/usr/bin/env python3
"""Affiches YouTube des films complets, en 1920x1080, avec la même étiquette que les couvertures TikTok (« … · FILM COMPLET »).
  miniatures.py messi djokovic ronaldo      écrit films/<film>/miniature.jpg (à utiliser d'abord), puis miniature_b.jpg, miniature_c.jpg…
Le crédit de chaque photo est dans la description de la vidéo. Le coin en bas à droite reste vide : YouTube y affiche la durée."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = pathlib.Path(__file__).resolve().parents[1]; POLICE = str(R / "films/messi-le-doigt-vers-le-ciel/fonts/cond.ttf"); W, H = 1920, 1080; CREME, JAUNE, NUIT = (245, 238, 224), (255, 200, 60), (8, 12, 22)
FILMS = {"messi": ("messi-le-doigt-vers-le-ciel", "MESSI · FILM COMPLET", {      # nom : (image, centre x, centre y, hauteur visible, lumière), côté du texte, lignes (texte, couleur)
    "miniature": (("reelles/geste.jpg", .665, .36, .80, 1.05), "droite", [("À QUI", CREME), ("PARLE-T-IL", CREME), ("DANS LE CIEL ?", JAUNE)]),
    "miniature_b": (("ciel.jpg", .66, .56, .80, 1.25), "droite", [("CE GESTE", CREME), ("EST POUR", CREME), ("MAMIE", JAUNE)]),
    "miniature_c": (("terrain.jpg", .635, .57, .66, 1.1), "droite", [("2 MOTS", JAUNE), ("ONT TOUT", CREME), ("CHANGÉ", CREME)])}),
    "djokovic": ("djokovic-le-mur", "DJOKOVIC · FILM COMPLET", {
    "miniature": (("entree.jpg", .63, .68, .60, 1.3), "droite", [("11 ANS.", JAUNE), ("IL JOUE ICI.", CREME)]),
    "miniature_b": (("reelles/or_paris.jpg", .39, .41, .80, 1.0), "gauche", [("SON PARTENAIRE", CREME), ("ÉTAIT UN MUR", JAUNE)])}),
    "ronaldo": ("ronaldo-la-porte-de-derriere", "RONALDO · FILM COMPLET", {
    "miniature": (("timide.jpg", .84, .5, .92, 1.25), "droite", [("IL AVAIT FAIM.", CREME), ("UNE PORTE", CREME), ("S'OUVRE.", JAUNE)]),
    "miniature_b": (("papillon.jpg", .74, .42, .66, 1.2), "droite", [("UN PAPILLON", JAUNE), ("SUR SES", CREME), ("LARMES", CREME)])})}


def miniature(src, cx, cy, part, lum, etiquette, cote, lignes, large=850, bas=900):
    im = Image.open(src).convert("RGB"); w, h = im.size; e = H / (h * part); x, y = int(W / 2 - cx * w * e), int(min(0, max(H - h * e, H / 2 - cy * h * e))); im = ImageEnhance.Brightness(im.resize((int(w * e), int(h * e)), Image.LANCZOS)).enhance(lum); w, h = im.size
    fond = im.crop((max(0, w - 200), -y, w, -y + H) if cote == "droite" else (0, -y, 200, -y + H)).resize((W, H)).filter(ImageFilter.GaussianBlur(90)); m = Image.new("L", (w, 1), 255)      # là où la photo s'arrête, elle se prolonge en flou
    for i in range(260):
        if x + w < W: m.putpixel((w - 1 - i, 0), int(255 * i / 260))
        if x > 0: m.putpixel((i, 0), int(255 * i / 260))
    fond.paste(im, (x, y), m.resize((w, h))); v = Image.new("L", (W, 1)); v.putdata([int(205 * min(1, max(0, ((i if cote == "droite" else W - i) - 780) / 480))) for i in range(W)]); im = Image.composite(Image.new("RGB", (W, H), NUIT), fond, v.resize((W, H)))
    P = lambda k: ImageFont.truetype(POLICE, k); X = W - 60 - large / 2 if cote == "droite" else 60 + large / 2; tailles = []
    for t, _ in lignes:
        k = 380 if len(lignes) < 3 else 270
        while P(k).getlength(t) > large: k -= 2
        tailles.append(k)
    accent = 34 if lignes[0][0][0] in "ÀÉÈÊ" else 0; haut = 96 + accent + sum(int(k * .72) + 44 for k in tailles); Y = (min(bas, H - 60) - haut) / 2 + 40; d = ImageDraw.Draw(im); l = P(74).getlength(etiquette); d.rounded_rectangle((X - l / 2 - 30, Y - 46, X + l / 2 + 30, Y + 50), 12, fill=JAUNE); d.text((X, Y + 3), etiquette, (12, 14, 20), font=P(74), anchor="mm"); Y += 50 + accent
    for (t, c), k in zip(lignes, tailles):
        Y += int(k * .72) + 44; o = Image.new("L", (W, H), 0); ImageDraw.Draw(o).text((X + 5, Y + 8), t, 240, font=P(k), anchor="ms"); im.paste((0, 0, 0), mask=o.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im); d.text((X, Y), t, c, font=P(k), anchor="ms")
    return im


if __name__ == "__main__":
    for f in sys.argv[1:]:
        dossier, etiquette, L = FILMS[f]
        for nom, ((img, *z), cote, lignes) in L.items(): miniature(R / "films" / dossier / "assets/photos" / img, *z, etiquette, cote, lignes).save(R / "films" / dossier / f"{nom}.jpg", quality=92)
        print(f, *L)
