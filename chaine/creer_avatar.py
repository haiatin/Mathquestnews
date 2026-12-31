"""Photo de profil de la chaîne (1080x1080) : la figurine bras au ciel, maillot blanc neutre avec une étoile, pour tous les sports. Demande opencv."""
import math, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ICI = pathlib.Path(__file__).parent; PHOTO = ICI.parent / "films/messi-le-doigt-vers-le-ciel/assets/photos/ciel.jpg"
JAUNE = (255, 196, 46)
im = np.array(Image.open(PHOTO).convert("RGB").crop((980, 580, 1740, 1340)))
H, S, V = cv2.split(cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int)); yy, xx = np.mgrid[:760, :760]
bleu = (yy > 250) & (yy < 505) & (xx > 230) & (xx < 530) & (H > 80) & (H < 130) & (S > 32) & (V > 50)
noir = (yy > 325) & (yy < 475) & (xx > 325) & (xx < 440) & (V < 115)
# 1. les bandes : on garde le relief du feutre (clarté), on prend la couleur et la clarté moyenne du blanc
lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32); flou = cv2.GaussianBlur
B = flou(cv2.dilate(bleu.astype(np.uint8), np.ones((5, 5))).astype(np.float32), (0, 0), 2.0)[..., None]
blanc = (yy > 330) & (yy < 480) & (xx > 295) & (xx < 470) & (S < 40) & (V > 120) & ~cv2.dilate((bleu | noir).astype(np.uint8), np.ones((9, 9))).astype(bool)
cible = lab.copy(); cible[..., 0] += lab[blanc][:, 0].mean() - lab[bleu][:, 0].mean(); cible[..., 1:] = lab[blanc][:, 1:].mean(0)
im2 = cv2.cvtColor(np.uint8(np.clip(lab * (1 - B) + cible * B, 0, 255)), cv2.COLOR_LAB2RGB)
# 2. le numéro : effacé, puis un peu de grain de feutre
M = cv2.dilate(noir.astype(np.uint8), np.ones((9, 9))); im2 = cv2.inpaint(im2, M * 255, 7, cv2.INPAINT_TELEA)
g = flou(np.random.default_rng(1).normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 1.1); g = g / g.std() * 5
im2 = np.uint8(np.clip(im2 + (g * flou(M.astype(np.float32), (0, 0), 2))[..., None], 0, 255))
# 3. l'étoile dorée, teinte dans le feutre
e = Image.new("L", (3040, 3040)); cx, cy, r = 383 * 4, 392 * 4, 62 * 4
ImageDraw.Draw(e).polygon([(cx + (r if k % 2 == 0 else r * .42) * math.sin(k * math.pi / 5), cy - (r if k % 2 == 0 else r * .42) * math.cos(k * math.pi / 5)) for k in range(10)], fill=255)
e = np.array(e.resize((760, 760), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255
relief = flou(im2, (0, 0), .6).astype(np.float32).mean(2, keepdims=True) / 185; im2 = im2 * (1 - e) + np.clip(np.array(JAUNE, np.float32) * np.clip(relief, .72, 1.12), 0, 255) * e
im = Image.fromarray(np.uint8(np.clip(im2, 0, 255))).resize((1080, 1080), Image.LANCZOS)
im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.2)).enhance(1.12)
halo = Image.new("L", (1080, 1080), 70); ImageDraw.Draw(halo).ellipse((200, 130, 880, 960), fill=255)
im = Image.composite(im, Image.new("RGB", im.size, (6, 10, 16)), halo.filter(ImageFilter.GaussianBlur(110)))
ImageDraw.Draw(im).ellipse((14, 14, 1066, 1066), outline=JAUNE, width=26); im.save(ICI / "avatar.jpg", quality=94)
