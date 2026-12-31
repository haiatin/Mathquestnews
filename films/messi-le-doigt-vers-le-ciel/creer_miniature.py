"""miniature.jpg (1920x1080) : la vraie photo du geste, un titre, le crédit."""
import pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = pathlib.Path(__file__).resolve().parent
im = Image.open(H / "assets/photos/reelles/geste.jpg").convert("RGB"); w, h = im.size
im = im.crop((0, h - round(w * 9 / 16), w, h)).resize((1920, 1080), Image.LANCZOS)
f = H / "fonts/cond.ttf"
voile = Image.new("L", (1920, 1080), 0); d = ImageDraw.Draw(voile)
for x in range(960, 1920): d.line([(x, 0), (x, 1080)], fill=int(150 * min(1, (x - 960) / 500)))
im = Image.composite(Image.new("RGB", im.size, (6, 10, 24)), im, voile)
ombre = Image.new("L", im.size, 0); o = ImageDraw.Draw(ombre); t = ImageDraw.Draw(im)
L = [("CE GESTE", 1445, 215, 210, (245, 238, 224)), ("EST POUR", 1445, 425, 210, (245, 238, 224)), ("MAMIE", 1445, 690, 380, (255, 200, 60))]
for s, x, y, k, _ in L: o.text((x + 6, y + 8), s, 230, font=ImageFont.truetype(str(f), k), anchor="mm")
im.paste((0, 0, 0), mask=ombre.filter(ImageFilter.GaussianBlur(14))); t = ImageDraw.Draw(im)
for s, x, y, k, c in L: t.text((x, y), s, c, font=ImageFont.truetype(str(f), k), anchor="mm")
t.text((1890, 1056), "PHOTO KIRILL VENEDIKTOV (SOCCER.RU) · CC BY-SA 3.0", (225, 220, 210), font=ImageFont.truetype(str(f), 26), anchor="rm")
im.save(H / "miniature.jpg", quality=92)
