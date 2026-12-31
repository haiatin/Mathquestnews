"""Vérifie que chaque titre, compteur et tampon reste dans l'image et au-dessus des sous-titres pendant qu'on le regarde, et que deux textes ne se touchent pas."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts")]
from engine import Doc, Stamp, text_width
import scene, decor

doc = Doc(HERE); film = scene.build_film(doc); res = doc.res()
B = [p[0] for p in film.plans] + [doc.duration]


def boite(i):
    if isinstance(i, decor.Compteur):
        n = f"{i.prefix}{i.value:,}{i.suffix}".replace(",", " "); w = text_width(res, n, i.size, "cond", .02); h = i.size * .72
        w = max(w, text_width(res, i.caption, i.cap, "cond", .06) if i.caption else 0)
        return i.x - w / 2, i.y - h, i.x + w / 2, i.y + (i.cap * 1.4 if i.caption else 0)
    w = text_width(res, i.text, i.size, "cond", i.track + .01 if hasattr(i, "track") else .06)
    if isinstance(i, Stamp):
        w *= 1.12; return i.x - w / 2, i.y - i.size * .75, i.x + w / 2, i.y + i.size * .75
    return i.x - w / 2, i.y - i.size * .72, i.x + w / 2, i.y + i.size * .03


T = [i for i in film.items if isinstance(i, (decor.Titre, decor.Compteur, Stamp))]
bad = 0; vus = {}
for i in T:
    b = boite(i); t0 = i.t_in + .45; dep = [x for x in B if x > i.t_in + .15]; k = 0; ecr = []
    fin = min(dep[0] if dep else doc.duration, i.t_out if i.t_out else 1e9); t = min(t0, fin - .05)
    while t <= fin - .02:
        x, y, z, r = film.camera(t); e = ((b[0] - x) * z, (b[1] - y) * z, (b[2] - x) * z, (b[3] - y) * z); ecr.append((t, e)); t += .2
    if not ecr:
        continue
    g, h, d, bas = min(e[0] for _, e in ecr), min(e[1] for _, e in ecr), max(e[2] for _, e in ecr), max(e[3] for _, e in ecr)
    m = [n for n, v in (("gauche %d" % (g + 1860), g < -1860), ("haut %d" % (h + 1035), h < -1035), ("droite %d" % (1860 - d), d > 1860), ("bas %d" % (800 - bas), bas > 800)) if v]
    if m:
        bad += 1; print(f"{i.t_in:6.1f}s {i.text if hasattr(i, 'text') else i.value!s:<34} {', '.join(m)}   largeur {d - g:.0f}")
    vus[i] = (i.t_in, i.t_out or 1e9, b, fin)
L = list(vus.items())
for a in range(len(L)):
    for c in range(a + 1, len(L)):
        (i, (s, o, p, f)), (j, (s2, o2, q, f2)) = L[a], L[c]
        if max(s, s2) + .3 < min(o, o2, max(f, f2)) and p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
            bad += 1; print("se touchent :", getattr(i, "text", getattr(i, "value", "")), "/", getattr(j, "text", getattr(j, "value", "")), round(max(s, s2), 1))
for j in [x for x in film.items if isinstance(x, decor.Tirage)]:
    w, h = j.size_from(doc.meta); q = (j.x - w / 2 - 46, j.y - h / 2 - 46, j.x + w / 2 + 46, j.y + h / 2 + j.fs * 2)
    for i, (s, o, p, f) in L:
        if not isinstance(i, Stamp) and p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
            bad += 1; print("sur la photo :", getattr(i, "text", getattr(i, "value", "")), j.key, "dépasse de", round(min(q[2] - p[0], p[2] - q[0])))
print(len(T), "textes vérifiés,", bad, "à corriger")
