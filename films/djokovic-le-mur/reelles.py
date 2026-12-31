"""Télécharge doucement les vraies photos de photos_libres.json (Wikimedia Commons) et tient reelles.json à jour. S'arrête au premier refus du site."""
import json, pathlib, time, urllib.error, urllib.request
H = pathlib.Path(__file__).resolve().parent; O = H / "assets/photos/reelles"; O.mkdir(parents=True, exist_ok=True); L = json.loads((H / "photos_libres.json").read_text())
for p in L:
    f = O / p["file"]
    if f.exists(): continue
    try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(p["url"], headers={"User-Agent": "photo-credits/1.0"}), timeout=60).read())
    except urllib.error.HTTPError as e: print(p["id"], "refus", e.code, "attendre", e.headers.get("Retry-After"), "s :", e.read()[:400].decode(errors="replace")); break
    print(p["id"], f.stat().st_size // 1024, "Ko", flush=True); time.sleep(6)
R = [{k: v for k, v in p.items() if k != "url"} for p in L if (O / p["file"]).exists()]; (H / "reelles.json").write_text(json.dumps(R, ensure_ascii=False, indent=1)); print(len(R), "sur", len(L))
