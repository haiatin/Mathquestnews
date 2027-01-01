"""planche.py sortie.jpg colonnes image… : une planche numérotée pour relire les images d'un coup."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
s, c, F = sys.argv[1], int(sys.argv[2]), [pathlib.Path(x) for x in sys.argv[3:]]; W, H = 2000 // c, 2000 // c * 9 // 16
o = Image.new("RGB", (W * c, (H + 26) * -(-len(F) // c)), "#111"); d = ImageDraw.Draw(o); p = ImageFont.load_default(18)
for i, f in enumerate(F):
    im = Image.open(f).convert("RGB"); im.thumbnail((W - 6, H)); x, y = i % c * W, i // c * (H + 26); o.paste(im, (x + (W - im.width) // 2, y)); d.text((x + 6, y + H + 2), f.stem, fill="#fd6", font=p)
o.save(s, quality=88)
