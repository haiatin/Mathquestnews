"""LA RÉPUBLIQUE DU RIF : un mur d'enquête autour d'une carte du Rif, environ 90 s.

La carte est au centre. Les photos de l'ouverture et du débarquement sont posées en mer, la bataille
au sud d'Anoual, Melilla à droite sur le liège, la guerre de 1925 à gauche. Tous les temps viennent
de la voix : doc.L(i) = début de la ligne i, doc.W(i, "mot") = le mot prononcé.
"""
from engine import (HILITE, MUSTARD,  WHITE, BigText, Card, Counter, Film, GeoMap, PenMark, Print, RegionFill,
                    Route, Stamp, StringLine, XMarker, SAMPLING, _rings_path, clamp, draw_text, ease_out_cubic, ramp)
import skia

K = 420000                                   # 66 px par km : Melilla et Ajdir sont a 5 900 px
LBL = dict(size=2.0, label_size=175)
STAMP_RED = (206, 44, 36)
GREY = (134, 130, 122)
BRICK = (146, 48, 30)                       # the Republic on the map
MAP = dict(sheet=(172, 160, 136), water=(46, 66, 74), land=(122, 106, 80), border=(64, 52, 38), relief=0.13, neighbor=(104, 92, 72),
           neighbor_line=(64, 52, 38), dark=(84, 74, 60), dark_line=(56, 46, 34), frame=(52, 42, 30))


class CounterFR(Counter):
    """Counter with French thousands (13 000) instead of 13,000."""

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.3) * self.fade(t)
        if a <= 0:
            return
        v = int(round(self.value * ease_out_cubic(ramp(t, self.t_in, self.dur))))
        txt = f"{self.prefix}{v:,}{self.suffix}".replace(",", " ")
        c.saveLayerAlpha(None, 255)
        tw = draw_text(c, res, txt, self.x, self.y, self.size, self.font, self.rgb, a, 0.03, "center")
        wp = skia.Paint(); wp.setBlendMode(skia.BlendMode.kDstOut)
        c.drawImageRect(res.wear(), skia.Rect.MakeXYWH(self.x - tw / 2 - 20, self.y - self.size, tw + 40, self.size * 1.15), SAMPLING, wp)
        c.restore()
        if self.caption:
            ca = ramp(t, self.t_in + self.dur * 0.6, 0.4) * self.fade(t)
            draw_text(c, res, self.caption, self.x, self.y + self.size * 0.36, self.size * 0.26, "cond", self.rgb, 0.9 * ca, 0.1, "center")


def under(item, z=5):
    item.z = z                               # routes run under the prints that hang over the sea
    return item


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look="wall")
    shot, cue, add = film.shot, film.cue, film.add

    data = doc.map("rif")
    zone = data["regions"].pop("Rif")        # approximate extent, only drawn once the narration gets there
    rif = add(GeoMap(data, K, look=MAP))
    rif.region_paths["Rif"] = _rings_path(zone, rif.w)
    anoual, ighriben, melilla = rif.place("Anoual"), rif.place("Ighriben"), rif.place("Melilla")
    ajdir, hoceima, arruit, fes = rif.place("Ajdir"), rif.place("Al Hoceïma"), rif.place("Monte Arruit"), rif.place("Fès")

    # ============================================================ OUVERTURE (1-4)
    add(BigText("1921", -250, -3350, 1700, W(1, "mille") - 0.1, t_out=E(1) - 0.1, rgb=(244, 240, 232), hit=0.5))
    add(XMarker(*anoual, "ANOUAL", t_in=W(1, "Anoual") - 0.1, side="right", **LBL))
    camp = add(Print("P01", 2500, -5900, 2800, rot=-1.2, t_in=W(2, "armée") - 0.15, label="ANOUAL, 1921", label_t=W(2, "camp")))
    add(StringLine(anoual, (3650, -5130), t_in=W(2, "armée"), dur=0.6, sag=0.02, width=16, persist=True))
    add(Stamp("DÉSASTRE", 2560, -5850, size=360, rot=-8, t_in=W(3, "débâcle") - 0.1, rgb=STAMP_RED))
    face = add(Print("P02", 6250, -6050, 1850, rot=1.6, t_in=W(4, "homme") - 0.1))
    title_t = E(4) + 0.35
    add(BigText("LA RÉPUBLIQUE DU RIF", 4350, -9150, 980, title_t, rgb=(244, 240, 232)))
    cue("boom", title_t, 0.55)

    shot(0.0, -200, -900, 0.215, 0.0, radius=9000, strength=0.35)
    shot(W(1, "Anoual") - 0.5, 1500, -1500, 0.34, -0.3, radius=5200, strength=0.4)
    shot(W(1, "montagnes"), anoual[0] + 500, anoual[1] - 100, 0.72, -0.6, radius=2300)
    shot(E(1) + 0.1, anoual[0] + 520, anoual[1] - 180, 0.78, -0.7, radius=2200)
    shot(W(2, "armée") + 0.6, 2500, -5600, 0.76, -0.4, radius=2300)
    shot(E(2) + 0.2, 2500, -5580, 0.785, -0.2, radius=2200)
    shot(W(3, "débâcle") + 0.3, 2520, -5560, 0.81, 0.3, radius=2100, strength=0.6)
    shot(W(4, "homme") + 0.5, 6150, -6050, 0.76, 0.6, radius=1700, strength=0.6)
    shot(E(4), 6250, -6250, 0.92, 0.9, radius=1500, strength=0.62)
    shot(title_t + 0.75, 4350, -7600, 0.385, 0.0, radius=5200, strength=0.45)
    shot(L(5) - 0.1, 4350, -7560, 0.375, -0.1, radius=5200, strength=0.45)

    # ============================================================ MELILLA (5-8)
    add(StringLine((6250, -4770), melilla, t_in=L(5) + 0.1, dur=0.9, sag=0.03, width=18))
    add(XMarker(*melilla, "MELILLA", t_in=W(5, "Melilla") - 0.15, side="right", **LBL))
    school = add(Print("P03", 14600, -4100, 3300, rot=1.0, t_in=E(5) - 0.05, label="ABDELKRIM À MELILLA, 1918", label_t=W(6, "journaliste")))
    add(StringLine(melilla, (12990, -3260), t_in=E(5) - 0.35, dur=0.6, sag=0.09, width=18))
    hx, hy = doc.on(school, 0.052, 0.34)
    add(PenMark("ellipse", hx, hy, 560, 800, t_in=W(6, "Abdelkrim") - 0.1, dur=0.6, width=20, rgb=HILITE, seed=4))
    px, py = doc.on(school, 0.115, 0.70)
    add(Stamp("DÉTENU", px, py, size=210, rot=-10, t_in=W(7, "prison") - 0.12, rgb=STAMP_RED))
    add(under(Route(melilla, ajdir, t_in=W(8, "quitte") - 0.1, dur=1.2, bend=0.16, width=42), 28))
    add(XMarker(*ajdir, "AJDIR, 1919", t_in=W(8, "rentre"), side="left", **LBL))

    shot(L(5) + 0.9, 6500, -4000, 0.52, 0.0, radius=3200)
    shot(W(5, "Melilla") + 0.5, melilla[0] + 700, melilla[1] - 100, 0.72, 0.2, radius=2300)
    shot(E(5) + 0.1, 10300, -3500, 0.37, 0.2, radius=5200, strength=0.4)
    shot(L(6) + 0.8, 14400, -3760, 0.7, 0.4, radius=2600)
    shot(W(6, "professeur"), 14450, -3660, 0.71, 0.5, radius=2600)
    shot(E(6), 14350, -3640, 0.73, 0.5, radius=2500)
    shot(W(7, "Espagnols"), hx + 620, hy + 420, 1.36, 0.7, radius=1350, strength=0.62)
    shot(E(7) + 0.15, hx + 560, hy + 440, 1.44, 0.9, radius=1300, strength=0.62)
    shot(W(8, "quitte") + 0.5, 4600, -2700, 0.42, 0.0, radius=4800, strength=0.4)
    shot(W(8, "Ajdir"), 1500, -2500, 0.55, -0.3, radius=3600, strength=0.45)
    shot(E(8) + 0.3, 700, -2400, 0.62, -0.4, radius=2900, strength=0.5)

    # ============================================================ ANOUAL (9-14)
    cue("riser", L(9) - 1.2, 0.45, dur=1.1)
    silv = add(Print("P04", 3900, 2300, 2900, rot=-1.0, t_in=W(9, "général") - 0.15, label="GÉNÉRAL FERNÁNDEZ SILVESTRE", label_t=W(9, "Silvestre")))
    add(under(Route(melilla, (anoual[0] + 150, anoual[1] - 40), t_in=W(9, "avance") - 0.1, dur=1.3, bend=-0.32, width=46, rgb=STAMP_RED), 28))
    post = add(Print("P05", 100, 2300, 2700, rot=1.4, t_in=W(10, "postes") - 0.15, label="IGHRIBEN, 1921", label_t=W(10, "loin")))
    add(XMarker(*ighriben, "IGHRIBEN", t_in=W(10, "isolés"), side="left", **LBL))
    add(StringLine(ighriben, (100, 1270), t_in=W(10, "postes"), dur=0.6, sag=0.04, width=15))
    add(CounterFR(-800, 4750, 860, 300, W(11, "trois") - 0.1, dur=0.7, caption="ASSIÉGÉS"))
    add(CounterFR(1150, 4750, 860, 30, W(11, "trentaine") - 0.15, dur=0.6, prefix="≈ ", caption="RESCAPÉS"))
    for k, rot in enumerate((42, -42)):
        add(PenMark("strike", anoual[0], anoual[1], 620, 40, t_in=W(12, "tombe") - 0.1 + 0.16 * k, dur=0.22, width=46, rot=rot,
                    rgb=STAMP_RED, seed=6 + k))
    well = add(Print("P06", 7900, 2300, 2500, rot=1.2, t_in=W(13, "Monte") - 0.1, label="MONTE ARRUIT, ÉTÉ 1921", label_t=W(13, "Arruit") + 0.2))
    t_dark = W(13, "tués")
    well.dim = lambda t: 0.42 * ramp(t, t_dark, 0.9)
    add(XMarker(*arruit, "MONTE ARRUIT", t_in=W(13, "Monte"), side="right", **LBL))
    add(StringLine(arruit, (7900, 1240), t_in=W(13, "Monte") + 0.1, dur=0.6, sag=0.04, width=15))
    add(CounterFR(7900, 5150, 1000, 13000, W(14, "Plus") - 0.1, dur=0.85, prefix="+ ", caption="MORTS, BILAN ESPAGNOL"))
    for k in range(4):
        cue("heartbeat", L(13) + 0.2 + k * 0.95, 0.5)

    shot(W(9, "général") + 0.55, 3900, 2660, 0.73, -0.5, radius=2400)
    shot(W(9, "avance") - 0.1, 3900, 2650, 0.75, -0.4, radius=2400)
    shot(W(9, "baie"), 3700, -1500, 0.46, 0.0, radius=4300, strength=0.42)
    shot(E(9) + 0.1, 3300, -1500, 0.49, 0.1, radius=4200, strength=0.42)
    shot(W(10, "isolés") + 0.2, 200, 2500, 0.68, 0.5, radius=2500)
    shot(E(10), 100, 2660, 0.72, 0.7, radius=2400)
    shot(W(11, "trois") + 0.4, 120, 3960, 0.61, 0.4, radius=2900, strength=0.5)
    shot(E(11), 180, 3990, 0.63, 0.2, radius=2800, strength=0.5)
    shot(W(12, "Anoual") + 0.1, anoual[0] + 300, anoual[1] + 60, 0.88, -0.4, radius=1900)
    shot(E(12) + 0.1, anoual[0] + 260, anoual[1] + 20, 1.0, -0.6, radius=1700)
    shot(W(13, "Arruit") + 0.5, 7800, 2250, 0.62, 0.4, radius=2700, strength=0.55)
    shot(W(13, "tués"), 7900, 2640, 0.71, 0.7, radius=2200, strength=0.62)
    shot(E(13) + 0.1, 7900, 2660, 0.735, 0.8, radius=2100, strength=0.66)
    shot(W(14, "Plus") + 0.25, 7900, 4480, 0.64, 0.3, radius=2600, strength=0.58)
    shot(E(14) + 0.35, 7900, 4540, 0.68, 0.1, radius=2500, strength=0.58)

    # ============================================================ LA RÉPUBLIQUE (15-20)
    cue("riser", L(15) - 1.0, 0.45, dur=0.95)
    chiefs = add(Print("P07", -4700, -6000, 2900, rot=-1.3, t_in=W(15, "tribus") - 0.1, label="ABDELKRIM À AJDIR, 1925", label_t=W(15, "rassemblent")))
    add(RegionFill(rif, ["Rif"], BRICK, W(15, "indépendance") + 0.2, to_rgb=GREY, t_change=W(22, "moins") - 0.1, alpha=0.88))
    cue("impact", W(15, "république"), 0.4)
    add(Card(-4300, 350, 3000, 1720, W(16, "gaz") - 0.15, title="YPÉRITE, 1923-1927", lines=("GAZ MOUTARDE LARGUÉ PAR AVION.", "JAMAIS RECONNU OFFICIELLEMENT", "PAR L'ESPAGNE."),
             rgb=(26, 23, 21), text_rgb=(240, 232, 214), accent=HILITE, rot=-1.0, title_size=380, body_size=190))
    add(under(Route((ajdir[0] - 500, ajdir[1] + 500), (-2200, 2450), t_in=W(17, "attaque") - 0.2, dur=1.2, bend=0.08, width=60), 6))
    add(BigText("ZONE FRANÇAISE", -3560, 2580, 330, W(17, "française") - 0.45))
    time_ = add(Print("P08", -14300, -3900, 1800, rot=-1.6, t_in=W(17, "monde") - 0.2, label="TIME, 17 AOÛT 1925", label_t=W(17, "nom") - 0.1))
    guns = add(Print("P11", -17600, -3900, 2900, rot=1.2, t_in=W(18, "envoie") - 0.2, label="CONVOI D'OBUS, 1925", label_t=W(18, "Deux")))
    add(CounterFR(-16100, -350, 1050, 200000, W(18, "deux cent") - 0.25, dur=0.9, prefix="+ ", caption="SOLDATS FRANÇAIS ET ESPAGNOLS"))
    ceuta = rif.w((-0.0187, -0.0173))
    add(under(Route(melilla, hoceima, t_in=L(19) + 0.1, dur=1.3, bend=0.22, width=46, rgb=STAMP_RED)))
    add(under(Route(ceuta, hoceima, t_in=L(19) + 0.1, dur=1.4, bend=-0.12, width=46, rgb=STAMP_RED)))
    add(XMarker(*hoceima, "AL HOCEÏMA", t_in=W(19, "Al Hoce") - 0.1, side="left", size=3.2, label_size=109))
    news = add(Print("P09", -900, -6150, 2500, rot=0.8, t_in=W(19, "ancien") - 0.35, paper=True))
    nx, ny = doc.on(news, 0.5, 0.1295)
    add(PenMark("highlight", nx, ny, 0.93 * 2500, 0, t_in=W(19, "Abdelkrim") - 0.2, dur=0.6, width=190, rot=0.8))
    train = add(Print("P10", -5900, 4300, 3000, rot=-1.2, t_in=W(20, "Abdelkrim") - 0.45, label="FÈS, 1926", label_t=W(20, "Abdelkrim") + 0.2))
    add(XMarker(*fes, "FÈS", t_in=W(20, "Abdelkrim") - 0.2, side="right", **LBL))

    shot(W(15, "rassemblent") + 0.2, -4650, -5610, 0.68, -0.5, radius=2500)
    shot(W(15, "proclament"), -4640, -5600, 0.69, -0.4, radius=2500)
    shot(W(15, "république") - 0.2, -1900, -2600, 0.3, 0.0, radius=7000, strength=0.3)
    shot(E(15) + 0.1, -1900, -2400, 0.31, 0.1, radius=7000, strength=0.3)
    shot(W(16, "gaz") + 0.5, -4250, 430, 0.78, -0.4, radius=2300, strength=0.6)
    shot(E(16) + 0.15, -4300, 460, 0.85, -0.5, radius=2100, strength=0.62)
    shot(W(17, "attaque") + 0.4, -1200, 0, 0.41, 0.0, radius=4800, strength=0.42)
    shot(W(17, "française") + 0.2, -2100, 1330, 0.41, 0.1, radius=4600, strength=0.42)
    shot(W(17, "monde") + 0.55, -14300, -3500, 0.6, -0.6, radius=2200, strength=0.6)
    shot(E(17) + 0.1, -14300, -3510, 0.625, -0.8, radius=2100, strength=0.6)
    shot(W(18, "envoie") + 0.5, -17550, -3530, 0.69, 0.5, radius=2500)
    shot(W(18, "européennes"), -17450, -3520, 0.71, 0.4, radius=2500)
    shot(W(18, "deux cent") + 0.35, -16100, -1500, 0.45, 0.1, radius=4200, strength=0.45)
    shot(E(18) + 0.1, -16100, -1430, 0.47, 0.0, radius=4100, strength=0.45)
    shot(W(19, "Espagne"), -900, -3900, 0.31, 0.0, radius=7000, strength=0.3)
    shot(W(19, "Hoceïma") + 0.35, 100, -3100, 0.46, -0.2, radius=4500, strength=0.4)
    shot(W(19, "journal"), -900, -6900, 0.86, 0.5, radius=1900, strength=0.58)
    shot(E(19) + 0.2, -900, -7100, 1.08, 0.8, radius=1600, strength=0.6)
    shot(W(20, "Abdelkrim") + 0.1, -5900, 4560, 0.66, -0.3, radius=2700, strength=0.52)
    shot(E(20) + 0.5, -5900, 4640, 0.745, -0.7, radius=2300, strength=0.58)

    # ============================================================ FINAL (21-23)
    add(Print("P12", -14700, 4300, 1950, rot=1.4, t_in=L(21) + 0.05))
    add(StringLine((-7330, 3480), (-14700, 3060), t_in=L(21) - 0.1, dur=0.7, sag=0.02, width=15))
    for y, year, what, t in ((3880, "1926", "EXIL", W(21, "vingt") - 0.1), (5080, "1947", "ÉVASION", W(21, "échappe") - 0.1)):
        add(BigText(year, -12650, y, 640, t, rgb=(30, 26, 22), bar=HILITE, bar_h=0.92, shadow=False))
        add(BigText(what, -12650, y + 370, 250, t + 0.25))
    add(RegionFill(rif, ["Rif"], BRICK, W(23, "nom") - 0.1, alpha=0.95))

    shot(L(21) + 0.7, -14300, 4380, 0.66, 0.6, radius=2200, strength=0.58)
    shot(W(21, "Réunion"), -13950, 4450, 0.63, 0.5, radius=2500, strength=0.55)
    shot(E(21) + 0.1, -13850, 4460, 0.645, 0.4, radius=2500, strength=0.55)
    shot(W(22, "moins") - 0.1, -1800, -1700, 0.27, 0.0, radius=7000, strength=0.3)
    shot(E(22) + 0.2, -1800, -1700, 0.25, 0.0, radius=8000, strength=0.28)
    shot(W(23, "résonne"), -1300, -1900, 0.14, 0.0, radius=17000, strength=0.14)
    shot(film.duration, -1100, -1800, 0.104, 0.0, radius=26000, strength=0.06)

    film.room_tone = [[0, film.duration]]
    film.fade_in, film.fade_out = 0.9, 2.2
    return film
