#!/usr/bin/env python3
"""Couvertures TikTok en 1080x1920. Le profil ne montre que le centre (3:4, de y = 240 à y = 1680) : le visage et le titre y tiennent en entier.
  couvertures.py messi djokovic ronaldo écrit films/<film>/couvertures/*.jpg et planche.jpg (ce que montre le profil)"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = pathlib.Path(__file__).resolve().parents[1]; POLICE = str(R / "films/messi-le-doigt-vers-le-ciel/fonts/cond.ttf"); W, H, HI = 1080, 1920, 1500      # HI : hauteur occupée par l'image, au-dessus du titre
CREME, JAUNE = (245, 238, 224), (255, 200, 60)
FILMS = {"messi": ("messi-le-doigt-vers-le-ciel", {      # nom : (image, centre x, centre y, hauteur visible), étiquette, lignes (texte, couleur), décalage de l'image vers le bas
    "film": (("reelles/portrait.jpg", .5, .3, .7), "MESSI · FILM COMPLET", [("À QUI PARLE-T-IL", CREME), ("DANS LE CIEL ?", JAUNE)]),
    "vertical_1": (("tireur.jpg", .45, .5, 1), "MESSI · 1", [("À QUI PARLE-T-IL", CREME), ("AVANT LE PENALTY ?", JAUNE)]),
    "vertical_2": (("mamie.jpg", .5, .5, 1), "MESSI · 2", [("2 MOTS DE MAMIE", JAUNE), ("ONT TOUT CHANGÉ", CREME)]),
    "vertical_3": (("reelles/larmes.jpg", .42, .5, 1), "MESSI · 3", [("4 FINALES PERDUES", JAUNE), ("IL ARRÊTE TOUT", CREME)], 230)}),
    "djokovic": ("djokovic-le-mur", {
    "film": (("reelles/or_paris.jpg", .57, .42, .95), "DJOKOVIC · FILM COMPLET", [("SON PARTENAIRE", CREME), ("ÉTAIT UN MUR", JAUNE)], 130),
    "vertical_1": (("entree.jpg", .5, .6, .86), "DJOKOVIC · 1", [("IL JOUAIT LÀ OÙ", CREME), ("LES BOMBES TOMBAIENT", JAUNE)]),
    "vertical_2": (("sac.jpg", .47, .52, .86), "DJOKOVIC · 2", [("LE SAC DE SES 6 ANS", JAUNE), ("A TOUT CHANGÉ", CREME)]),
    "vertical_3": (("stade.jpg", .44, .56, .8), "DJOKOVIC · 3", [("ILS CRIENT « ROGER »", CREME), ("IL ENTEND « NOVAK »", JAUNE)])}),
    "ronaldo": ("ronaldo-la-porte-de-derriere", {
    "film": (("reelles/portugal11.jpg", .555, .42, .62), "RONALDO · FILM COMPLET", [("À 12 ANS,", CREME), ("IL AVAIT FAIM", JAUNE)], 200),
    "vertical_1": (("timide.jpg", .6, .52, .95), "RONALDO · 1", [("IL AVAIT FAIM", CREME), ("UNE PORTE S'OUVRE", JAUNE)]),
    "vertical_2": (("touche.jpg", .655, .5, .5), "RONALDO · 2", [("SON PÈRE N'A", CREME), ("JAMAIS VU ÇA", JAUNE)]),
    "vertical_3": (("papillon.jpg", .53, .42, .7), "RONALDO · 3", [("UN PAPILLON", JAUNE), ("SUR SES LARMES", CREME)])})}


def couverture(src, cx, cy, part, etiquette, lignes, bas=0):
    im = Image.open(src).convert("RGB"); w, h = im.size; ch = h * part; cw = ch * W / HI
    if cw > w: cw, ch = w, w * HI / W
    x, y = min(max(cx * w - cw / 2, 0), w - cw), min(max(cy * h - ch / 2, 0), h - ch); fond = Image.new("RGB", (W, H), (8, 12, 22)); im = im.resize((W, HI), Image.LANCZOS, (x, y, x + cw, y + ch))
    if bas: fond.paste(im.crop((0, 0, W, 60)).resize((W, bas + 60)).filter(ImageFilter.GaussianBlur(40)))      # l'image descend : le haut est prolongé en flou
    m = Image.new("L", (1, HI)); m.putdata([255 if not bas else min(255, j * 4) for j in range(HI)]); fond.paste(im, (0, bas), m.resize((W, HI))); im = fond
    v = Image.new("L", (1, H)); v.putdata([int(max(255 * min(1, max(0, (j - 960) / (HI - 980))) ** .8, 120 * max(0, 1 - j / 420))) for j in range(H)]); im = Image.composite(Image.new("RGB", (W, H), (8, 12, 22)), im, v.resize((W, H)))
    d = ImageDraw.Draw(im); P = lambda k: ImageFont.truetype(POLICE, k); y = 1555
    for t, c in reversed(lignes):
        k = 250
        while P(k).getlength(t) > 900: k -= 2
        o = Image.new("L", (W, H), 0); ImageDraw.Draw(o).text((W / 2 + 4, y + 7), t, 235, font=P(k), anchor="ms"); im.paste((0, 0, 0), mask=o.filter(ImageFilter.GaussianBlur(12))); d.text((W / 2, y), t, c, font=P(k), anchor="ms"); y -= int(k * .74 + 42)
    l = P(54).getlength(etiquette); d.rounded_rectangle((W / 2 - l / 2 - 26, y - 62, W / 2 + l / 2 + 26, y + 14), 10, fill=JAUNE); d.text((W / 2, y - 24), etiquette, (12, 14, 20), font=P(54), anchor="mm")
    return im


for f in sys.argv[1:]:
    dossier, C = FILMS[f]; D = R / "films" / dossier; (D / "couvertures").mkdir(exist_ok=True); pl = Image.new("RGB", (len(C) * 370 + 10, 500), (18, 18, 18))
    for i, (n, ((img, *z), e, L, *b)) in enumerate(C.items()):
        im = couverture(D / "assets/photos" / img, *z, e, L, *b); im.save(D / f"couvertures/{n}.jpg", quality=92); pl.paste(im.crop((0, 240, W, 1680)).resize((360, 480)), (10 + i * 370, 10))
    pl.save(D / "couvertures/planche.jpg", quality=90); print(*sorted(p.name for p in (D / "couvertures").iterdir()))
