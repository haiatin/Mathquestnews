"""Vérifie que chaque texte (titres, compteurs, noms de villes, étiquettes, bouton) reste dans l'image et au-dessus des sous-titres pendant qu'on le regarde, et que deux textes ne se touchent pas.
Signale aussi les plans de plus de 5 secondes, et le temps passé devant une porte fermée."""
BAS, HAUT, COTE = 690, -1000, 1840      # limites à l'écran, en unités de 3840 x 2160 autour du centre : les sous-titres commencent à 714
import bisect, math, pathlib, sys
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
    if isinstance(i, decor.Ville): return i.boite(res)
    if isinstance(i, decor.Etiquette): return i.x, i.y, i.x + text_width(res, i.text, i.size, "cond", .04) + .6 * i.size, i.y + 1.3 * i.size
    if isinstance(i, decor.Bouton): w = text_width(res, i.text, i.size, "cond", .05) + 1.3 * i.size; return i.x - w / 2, i.y - .86 * i.size, i.x + w / 2, i.y + .86 * i.size
    w = text_width(res, i.text, i.size, "cond", i.track + .01 if hasattr(i, "track") else .06)
    if isinstance(i, Stamp):
        w *= 1.12; return i.x - w / 2, i.y - i.size * .75, i.x + w / 2, i.y + i.size * .75
    return i.x - w / 2, i.y - i.size * .72, i.x + w / 2, i.y + i.size * .03


def reste(t, b):
    """Vrai tant que le plan en cours regarde encore le panneau de ce texte."""
    k = max(0, bisect.bisect_right(B, t) - 1); x, y = film.plans[min(k, len(film.plans) - 1)][3][:2]
    return abs((b[0] + b[2]) / 2 - x) < .6 * decor.PW and abs((b[1] + b[3]) / 2 - y) < .6 * decor.PH


T = [i for i in film.items if isinstance(i, (decor.Titre, decor.Compteur, decor.Ville, decor.Etiquette, decor.Bouton, Stamp))]
bad = 0; vus = {}
for i in T:
    b = boite(i); t0 = i.t_in + .45; dep = [x for x in B if x > i.t_in + .15]; k = 0; ecr = []
    fin = min(doc.duration, (i.t_out if i.t_out else 1e9) + .02) if not isinstance(i, decor.Ville) else min(dep[0] if dep else 1e9, doc.duration); t = min(t0, fin - .05)
    while t <= fin - .02 and reste(t, b):
        x, y, z, r = film.camera(t); e = ((b[0] - x) * z, (b[1] - y) * z, (b[2] - x) * z, (b[3] - y) * z); ecr.append((t, e)); t += .2
    if not ecr:
        continue
    g, h, d, bas = min(e[0] for _, e in ecr), min(e[1] for _, e in ecr), max(e[2] for _, e in ecr), max(e[3] for _, e in ecr)
    m = [n for n, v in (("gauche %d" % (g + COTE), g < -COTE), ("haut %d" % (h - HAUT), h < HAUT), ("droite %d" % (COTE - d), d > COTE), ("bas %d" % (BAS - bas), bas > BAS)) if v]
    if m:
        bad += 1; print(f"{i.t_in:6.1f}s {i.text if hasattr(i, 'text') else i.value!s:<34} {', '.join(m)}   largeur {d - g:.0f}")
    vus[i] = (i.t_in, i.t_out or 1e9, b, fin)
L = list(vus.items())
for a in range(len(L)):
    for c in range(a + 1, len(L)):
        (i, (s, o, p, f)), (j, (s2, o2, q, f2)) = L[a], L[c]
        if max(s, s2) + .3 < min(o, o2, max(f, f2)) and p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
            bad += 1; print("se touchent :", getattr(i, "text", getattr(i, "value", "")), "/", getattr(j, "text", getattr(j, "value", "")), round(max(s, s2), 1))
F = B[1:] + [doc.duration]
for (t, go, a, b), f in zip(film.plans, F):
    if f - max(0, t) > 5: print(f"long : {t:.1f} s, {f - max(0, t):.1f} s")
print(len(B), "plans,", round(doc.duration / len(B), 2), "s en moyenne ; portes fermées :", round(sum(max(0, b - a) for a, b in film.passages if b), 1), "s")
print(len(T), "textes vérifiés,", bad, "à corriger")
