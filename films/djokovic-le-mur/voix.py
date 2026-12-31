#!/usr/bin/env python3
"""La voix de Paul (ElevenLabs) : une prise par chapitre (T01…) et par verticale (V1…), dans audio/takes/. Une prise payée n'est jamais écrasée.
  voix.py                 enregistre ce qui manque          voix.py T03 V2       refait ces prises dans T03_b, V2_b…
  voix.py --ecouter       fait écrire à Gemini ce qu'il entend, pour comparer au texte (audio/ecoute.json)
Les clés viennent de l'environnement : elles ne sont jamais écrites ni affichées."""
import base64, difflib, json, os, pathlib, re, subprocess, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from texte import CHAPITRES, COURTS, dit
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / "audio/takes"; VOIX, MODELE = "5l4ttmr4SKNgi0HnOelT", "eleven_v4"
TEXTES = {f"T{i:02d}": " ".join(b or a for a, b, _ in L) for i, (_, L) in enumerate(CHAPITRES, 1)} | {f"V{i}": " ".join(map(dit, L)) for i, (_, L) in enumerate(COURTS, 1)}


def poste(url, corps, h={}):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(corps).encode(), headers={"Content-Type": "application/json"} | h), timeout=240) as r: return r.read()
    except urllib.error.HTTPError as e: raise RuntimeError(f"HTTP {e.code} {e.read()[:300].decode(errors='replace')}") from None


def prise(j):
    nom, sortie = j
    try: mp3 = poste(f"https://api.elevenlabs.io/v1/text-to-speech/{VOIX}?output_format=mp3_44100_128", {"text": TEXTES[nom], "model_id": MODELE, "language_code": "fr"})
    except RuntimeError as e: return f"{sortie} : {e}"
    f = OUT / f"{sortie}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ac", "1", "-ar", "48000", str(f)], input=mp3, check=True)
    s = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
    return f"{sortie} : {len(TEXTES[nom])} caractères, {s:.1f} s, {len(TEXTES[nom].split()) / s:.2f} mots/s"


def ecoute(f):
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-b:a", "64k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    q = "Transcris exactement ce que tu entends, mot pour mot, en français, nombres en toutes lettres. Écris les noms propres comme ils sont prononcés. Réponds seulement avec la transcription."
    d = json.loads(poste("https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent", {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mpeg", "data": base64.b64encode(mp3).decode()}}, {"text": q}]}]}, {"x-goog-api-key": os.environ["GEMINI_API_KEY"].strip()}))
    return f.stem, "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); a = sys.argv[1:]
    if a[:1] == ["--ecouter"]:
        m = lambda t: re.findall(r"[^\W\d_]+", t.lower().replace("’", "'")); tout = {}
        with ThreadPoolExecutor(4) as e:
            for nom, t in e.map(ecoute, sorted(OUT.glob("*.wav")) if len(a) == 1 else [OUT / f"{x}.wav" for x in a[1:]]):
                tout[nom] = t; A, B = m(TEXTES[nom.split("_")[0]]), m(t); print(f"\n{nom}")
                for o, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
                    if o != "equal": print("  ", " ".join(A[max(0, i - 2):i]), "|", " ".join(A[i:j]) or "∅", "→", " ".join(B[k:l]) or "∅")
        f = HERE / "audio/ecoute.json"; f.write_text(json.dumps((json.loads(f.read_text()) if f.exists() else {}) | tout, ensure_ascii=False, indent=1)); sys.exit()
    J = [(n, n + "_" + next(c for c in "bcdefg" if not (OUT / f"{n}_{c}.wav").exists())) for n in a] or [(n, n) for n in TEXTES if not (OUT / f"{n}.wav").exists()]
    with ThreadPoolExecutor(3) as e: print(*e.map(prise, J), sep="\n")
