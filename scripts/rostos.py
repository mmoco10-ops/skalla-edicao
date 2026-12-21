#!/usr/bin/env python3
"""Centro da cara de cada pessoa ao longo do vídeo (câmara fixa: esquerda/direita), a cada 0,2 s.
Uso: rostos.py <video> <saida.json> <nome_esq> <nome_dir>"""
import sys, json, subprocess, numpy as np, cv2
vid, out, ne, nd = sys.argv[1:5]
W, H, FPS = 960, 540, 5
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
res = {ne: [], nd: []}
for i, f in enumerate(fr):
    fs = cas.detectMultiScale(f, 1.1, 5, minSize=(60, 60))
    for (x, y, w, h) in fs:
        if y > 300: continue
        k = ne if x + w / 2 < W / 2 else nd
        res[k].append([round(i / FPS, 2), (x + w / 2) * 2, (y + h / 2) * 2, w * 2])
# suavizar: mediana móvel de 1 s, interpolar a cada 0,2 s
s = {}
ts = np.arange(len(fr)) / FPS
for k, v in res.items():
    v = np.array(v); t, cx, cy, w = v.T
    med = lambda a: np.array([np.median(a[(t >= x - .5) & (t <= x + .5)]) if ((t >= x - .5) & (t <= x + .5)).any() else np.nan for x in ts])
    m = [med(a) for a in (cx, cy, w)]
    for a in m:
        ok = ~np.isnan(a); a[~ok] = np.interp(ts[~ok], ts[ok], a[ok])
    s[k] = {"t0": 0, "dt": 1 / FPS, "cx": m[0].round(1).tolist(), "cy": m[1].round(1).tolist(), "w": m[2].round(1).tolist(), "detecoes": len(v)}
json.dump(s, open(out, "w")); print({k: (v["detecoes"], round(float(np.median(v["cx"]))), round(float(np.median(v["cy"]))), round(float(np.median(v["w"])))) for k, v in s.items()})
