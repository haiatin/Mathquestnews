"""Recalcule quelques passages du film et les remet dans out/final.mp4, sans tout rendre : retoucher.py 187.5:192 306:320
Chaque passage est élargi aux images clés du film sous-titré, rendu, sous-titré, encodé pareil, puis recollé sans perte."""
import json, pathlib, subprocess, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; S = H.parents[1] / ".claude/skills/cinematic-film/scripts"; sys.path.insert(0, str(S))
from captions import Captions
O, FPS, W, HT = H / "out", 30, 1920, 1080; F = O / "final.mp4"; T = O / "retouches"; T.mkdir(exist_ok=True)
lance = lambda *c, **k: subprocess.run([str(x) for x in c], check=True, **k)
images = lambda f: int(lance("ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f, capture_output=True, text=True).stdout.strip().strip(","))
cles = [round(float(x.strip().strip(",")) * FPS) for x in lance("ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-of", "csv=p=0", F, capture_output=True, text=True).stdout.split()]
total = images(F); cles.append(total); cap = Captions("highlighter", W, HT, json.loads((H / "audio/timing.json").read_text()), str(H / "fonts")); morceaux, avant = [], 0


def garder(a, b):
    f = T / f"garde_{a}.mp4"; lance("ffmpeg", "-v", "error", "-y", "-ss", f"{a / FPS + (.001 if a else 0):.4f}", "-i", F, "-frames:v", b - a, "-an", "-c:v", "copy", f); assert images(f) == b - a, (f, images(f), b - a); morceaux.append(f)


for arg in sys.argv[1:]:
    t0, t1 = map(float, arg.split(":")); a = max(k for k in cles if k <= t0 * FPS); b = min(k for k in cles if k >= t1 * FPS); brut, neuf = T / f"brut_{a}.mp4", T / f"neuf_{a}.mp4"; print(f"{a / FPS:.2f} -> {b / FPS:.2f} s ({b - a} images)", flush=True)
    lance(sys.executable, S / "render.py", "--project", H, "--size", f"{W}x{HT}", "--crf", 12, "--t0", a / FPS, "--t1", b / FPS, "--workers", 4, "--out", brut, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); assert images(brut) == b - a
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", brut, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}", "-r", str(float(FPS)), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", neuf], stdin=subprocess.PIPE)
    for n in range(a, b):
        im = np.frombuffer(dec.stdout.read(W * HT * 3), np.uint8).reshape(HT, W, 3); l = cap.layer(n / FPS)
        if l is not None: im = np.clip(im * (1 - l[..., 3:4].astype(np.float32) / 255) + l[..., :3], 0, 255).astype(np.uint8)
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); dec.wait(); assert images(neuf) == b - a
    if a > avant: garder(avant, a)
    morceaux.append(neuf); avant = b
if avant < total: garder(avant, total)
(T / "liste.txt").write_text("".join(f"file '{m}'\n" for m in morceaux))
lance("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", T / "liste.txt", "-i", H / "audio/mix.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", O / "final_retouche.mp4")
print("images :", images(O / "final_retouche.mp4"), "sur", total)
