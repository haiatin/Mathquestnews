"""Burned-in caption styles, chunked from the voiceover timing. Used by burn_captions.py.

Captions are drawn in screen space on their own layer after the film finish, so they stay crisp.
Word times come from each line's letter share (the same estimate the scene uses for hits).

Styles:
  highlighter  condensed caps on a dark band, the current word swiped in yellow (grunge newsprint)
  clean        sentence case with a soft shadow over a bottom gradient (classic documentary subtitle)
  paper        typewriter text typing onto a torn paper strip
  redbar       white condensed caps on a red bar (matches name labels)
"""
import re

import numpy as np
import skia

from engine import HILITE, Res, ease_out_cubic, paint, ramp, spoken_time, text_width, draw_text

MAX_WORDS = {"highlighter": 8, "clean": 9, "paper": 8, "redbar": 5}


UNITS = ("zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize "
         "dix-sept dix-huit dix-neuf").split()
TENS = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 7: "soixante", 8: "quatre-vingt", 9: "quatre-vingt"}


def number_fr(n):
    """A number as it is spoken in French (0 to 9999), so that "1921" gets the time it really takes to say."""
    if n >= 1000:
        head = "mille" if n < 2000 else number_fr(n // 1000) + " mille"
        return head + (" " + number_fr(n % 1000) if n % 1000 else "")
    if n >= 100:
        head = "cent" if n < 200 else UNITS[n // 100] + " cent"
        return head + (" " + number_fr(n % 100) if n % 100 else "")
    if n < 20:
        return UNITS[n]
    t, u = divmod(n, 10)
    if t in (7, 9):
        u += 10
    return TENS[t] + (" et" if u in (1, 11) and t < 8 else "") + (" " + UNITS[u] if u else "")


def words_with_times(seg):
    """[(word as displayed, start time)] for one line: display text, spoken-text timing."""
    disp = []
    for w in seg["caption"].replace('"', "").split():
        if disp and (w in ":;!?" or w[0] == "»"):    # French puts a space before these: keep them on the word
            disp[-1] += "\u00a0" + w
        elif disp and disp[-1] == "«":               # and after an opening quote
            disp[-1] += "\u00a0" + w
        else:
            disp.append(w)
    spoken = [re.sub(r"\d+", lambda m: number_fr(int(m.group())), w) for w in disp]
    lens = [max(1, sum(ch.isalpha() for ch in w)) for w in spoken]
    s = sum(lens); acc = 0; out = []
    for w, l in zip(disp, lens):
        out.append((w, spoken_time(seg, acc / s))); acc += l
    return out


def _split(ws, mx, max_chars=44):
    """Best cut of one line into chunks: break after punctuation, never leave a lone word, never end on a small word."""
    n = len(ws); best = {n: (0.0, None)}
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, min(n, i + mx + 1) + 1):
            txt = " ".join(w for w, _ in ws[i:j])
            if j not in best or (len(txt) > max_chars and j > i + 1):
                continue
            last = ws[j - 1][0]
            cost = 10 + (len(txt) - max_chars * 0.64) ** 2 / (60.0 if max_chars > 30 else 20.0)
            cost += 25 if j == i + 1 and len(txt) < 10 else 0
            cost -= 9 if last[-1] in ".!?:" else 6 if last[-1] in ",;" else 0
            cost += 9 if j < n and len(last.strip(",.")) <= 3 else 0
            cost += 14 * sum(w[-1] in ".!?" for w, _ in ws[i:j - 1])       # two sentences on one card read badly
            if best.get(i) is None or cost + best[j][0] < best[i][0]:
                best[i] = (cost + best[j][0], j)
    out, i = [], 0
    while i < n:
        j = best[i][1]; out.append(ws[i:j]); i = j
    return out


def chunks_for(timing, style, portrait=False, max_chars=44):
    """[{'words': [(w, t)], 't0', 't1'}], breaking at punctuation where possible."""
    out = []
    for seg in timing["segments"]:
        line = [{"words": c, "t0": c[0][1]} for c in _split(words_with_times(seg), min(5, MAX_WORDS[style]) if portrait else MAX_WORDS[style], 22 if portrait else max_chars)]
        for a, b in zip(line, line[1:]):
            a["t1"] = b["t0"]
        line[-1]["t1"] = seg["end"] + 0.25
        out += line
    return out


class Captions:
    def __init__(self, style, width, height, timing, fonts_dir=None, scale=1.0, max_chars=44, base=None):
        self.style, self.W, self.H = style, width, height
        portrait = height > width                    # vertical: bigger type, above the TikTok / Reels / Shorts buttons
        self.k = width / 1080.0 * 1.28 if portrait else width / 1920.0 * scale       # scale > 1: bigger type for films watched on a phone (use fewer max_chars)
        self.base = base or (0.785 if portrait else 0.897)
        self.res = Res(width / 3840.0, None, fonts_dir)
        self.chunks = chunks_for(timing, style, portrait, max_chars)
        self.surface = skia.Surface.MakeRaster(skia.ImageInfo.Make(width, height, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType))

    def active(self, t):
        for c in self.chunks:
            if c["t0"] - 0.05 <= t < c["t1"]:
                return c
        return None

    def layer(self, t):
        """Premultiplied RGBA caption layer for time t, or None."""
        c = self.active(t)
        if c is None:
            return None
        with self.surface as cv:
            cv.clear(skia.Color(0, 0, 0, 0))
            getattr(self, "_" + self.style)(cv, c, t)
        return self.surface.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

    def _text(self, c, upper=False):
        txt = " ".join(w for w, _ in c["words"])
        return txt.upper() if upper else txt

    def _highlighter(self, cv, c, t):
        k = self.k; size = 66 * k; y = self.H * self.base; f = "cond"
        words = [w.upper() for w, _ in c["words"]]
        gap = size * 0.28
        widths = [text_width(self.res, w, size, f, 0.03) for w in words]
        total = sum(widths) + gap * (len(words) - 1)
        x = self.W / 2 - total / 2
        a = ramp(t, c["t0"] - 0.05, 0.12)
        cur = max(i for i, (_, wt) in enumerate(c["words"]) if wt <= t + 0.02) if t >= c["words"][0][1] else 0
        pad = 26 * k
        cv.drawRoundRect(skia.Rect.MakeXYWH(x - pad, y - size * 0.95, total + 2 * pad, size * 1.25), 6 * k, 6 * k, paint((10, 9, 8), 0.62 * a))
        for i, (w, wd) in enumerate(zip(words, widths)):
            if i == cur:
                # white word underneath; the yellow swipe reveals it in black only where the swipe has reached
                u = ease_out_cubic(ramp(t, c["words"][i][1], 0.12))
                box = skia.Rect.MakeXYWH(x - 10 * k, y - size * 0.78, (wd + 20 * k) * u, size * 0.92)
                draw_text(cv, self.res, w, x, y, size, f, (250, 247, 240), a, 0.03)
                cv.drawRect(box, paint(HILITE, 0.95 * a))
                cv.save(); cv.clipRect(box)
                draw_text(cv, self.res, w, x, y, size, f, (18, 16, 14), a, 0.03)
                cv.restore()
            else:
                cv.save(); cv.translate(3 * k, 4 * k)
                draw_text(cv, self.res, w, x, y, size, f, (0, 0, 0), 0.6 * a, 0.03)
                cv.restore()
                draw_text(cv, self.res, w, x, y, size, f, (250, 247, 240), a, 0.03)
            x += wd + gap

    def _clean(self, cv, c, t):
        k = self.k; size = 52 * k; f = "labelm"
        txt = self._text(c)
        a = ramp(t, c["t0"] - 0.05, 0.15) * (1 - ramp(t, c["t1"] - 0.12, 0.12))
        g = skia.GradientShader.MakeLinear([skia.Point(0, self.H * 0.68), skia.Point(0, self.H)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, int(190 * a))])
        gp = skia.Paint(); gp.setShader(g); cv.drawRect(skia.Rect.MakeXYWH(0, self.H * 0.68, self.W, self.H * 0.32), gp)
        lines = [txt]
        if text_width(self.res, txt, size, f) > self.W * 0.7:
            ws = txt.split(); half = len(ws) // 2 + (len(ws) % 2)
            lines = [" ".join(ws[:half]), " ".join(ws[half:])]
        y0 = self.H * 0.885 - (len(lines) - 1) * size * 1.25
        for i, ln in enumerate(lines):
            y = y0 + i * size * 1.25
            cv.save(); cv.translate(0, 3 * k)
            tw = text_width(self.res, ln, size, f)
            cv.drawString(ln, self.W / 2 - tw / 2, y, self.res.font(f, size), paint((0, 0, 0), 0.85 * a, blur=6 * k))
            cv.restore()
            draw_text(cv, self.res, ln, self.W / 2, y, size, f, (252, 250, 245), a, 0.0, "center")

    def _paper(self, cv, c, t):
        k = self.k; size = 42 * k; f = "mono"
        txt = self._text(c)
        tw = text_width(self.res, txt, size, f, 0.02)
        a = ramp(t, c["t0"] - 0.05, 0.12)
        W, H = tw + 64 * k, size * 1.75
        cv.save(); cv.translate(self.W / 2, self.H * 0.865); cv.rotate(-0.8)
        rng = np.random.default_rng(int(c["t0"] * 10))
        p = skia.Path(); n = 28
        p.moveTo(-W / 2, -H / 2)
        for i in range(1, n + 1):
            p.lineTo(-W / 2 + W * i / n, -H / 2 + rng.uniform(-3, 3) * k)
        for i in range(n + 1):
            p.lineTo(W / 2 - W * i / n, H / 2 + rng.uniform(-3, 3) * k)
        p.close()
        cv.save(); cv.translate(6 * k, 8 * k); cv.drawPath(p, paint((0, 0, 0), 0.5 * a, blur=8 * k)); cv.restore()
        cv.drawPath(p, paint((240, 236, 226), 0.97 * a))
        n_chars = len(txt) * ramp(t, c["t0"], 0.035 * len(txt) + 0.05)
        draw_text(cv, self.res, txt, -tw / 2, size * 0.32, size, f, (24, 22, 20), a, 0.02, reveal=n_chars + 0.999)
        cv.restore()

    def _redbar(self, cv, c, t):
        k = self.k; size = 60 * k; f = "cond"
        txt = self._text(c, upper=True)
        tw = text_width(self.res, txt, size, f, 0.04)
        u = ease_out_cubic(ramp(t, c["t0"] - 0.05, 0.22)); a = ramp(t, c["t0"] - 0.05, 0.08)
        W, H = tw + 50 * k, size * 1.22
        x0, y0 = self.W / 2 - W / 2, self.H * 0.865 - H * 0.72
        cv.drawRect(skia.Rect.MakeXYWH(x0 + 6 * k, y0 + 8 * k, W * u, H), paint((0, 0, 0), 0.45 * a, blur=8 * k))
        cv.drawRect(skia.Rect.MakeXYWH(x0, y0, W * u, H), paint((176, 24, 20), 0.97 * a))
        cv.save(); cv.clipRect(skia.Rect.MakeXYWH(x0, y0, W * u, H))
        draw_text(cv, self.res, txt, self.W / 2, y0 + H * 0.8, size, f, (252, 249, 242), a, 0.04, "center")
        cv.restore()
