"""Planches d'aperçu : apercu.py sortie.jpg t1 t2 …  (ou n° de phrase : p12 = 0,2 s avant la fin de la phrase 12). Trois images de front."""
import pathlib, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / ".claude/skills/cinematic-film/scripts")]


def lot(ts, w=960):
    from engine import Doc, Renderer
    import scene
    doc = Doc(H); r = Renderer(scene.build_film(doc), w, w * 9 // 16, doc); return [(t, Image.fromarray(r.frame(round(t * 30)))) for t in ts]


if __name__ == "__main__":
    sortie, *a = sys.argv[1:]; w = 960
    from engine import Doc
    doc = Doc(H); T = [doc.E(int(x[1:])) - .2 if x[0] == "p" else float(x) for x in a]; n = min(4, len(T))
    with ProcessPoolExecutor(n) as ex: R = dict(x for l in ex.map(lot, [T[i::n] for i in range(n)]) for x in l)
    col = 4 if len(T) > 6 else 3 if len(T) > 4 else 2; cw = 2400 // col; ch = cw * 9 // 16; P = Image.new("RGB", (cw * col, ch * -(-len(T) // col)))
    for i, t in enumerate(T):
        im = R[t].resize((cw, ch), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f"{t:.1f}", fill=(255, 255, 0)); P.paste(im, (i % col * cw, i // col * ch))
    P.save(sortie, quality=88); print(sortie, len(T))
