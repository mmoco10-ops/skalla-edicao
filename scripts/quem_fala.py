#!/usr/bin/env python3
"""Quem fala em cada segmento: energia de movimento na zona da boca de cada pessoa (câmara fixa).
Uso: quem_fala.py <video> <transcricao.json> '<nome>:x0,y0,x1,y1;<nome>:...'  (caixas na escala 960 px de largura)"""
import sys, json, subprocess, numpy as np
vid, tj, caixas = sys.argv[1], sys.argv[2], sys.argv[3]
cx = {n: tuple(map(int, c.split(","))) for n, c in (x.split(":") for x in caixas.split(";"))}
W, H, FPS = 960, 540, 10
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
mov = {n: np.r_[0, [np.abs(fr[i][y0:y1, x0:x1] - fr[i-1][y0:y1, x0:x1]).mean() for i in range(1, len(fr))]] for n, (x0, y0, x1, y1) in cx.items()}
d = json.load(open(tj))
for s in d["segmentos"]:
    a, b = int(s["inicio"] * FPS), int(s["fim"] * FPS) + 1
    e = {n: float(np.mean(m[a:b])) for n, m in mov.items()}
    tot = sum(e.values()) or 1
    s["movimento"] = {n: round(v / tot, 2) for n, v in e.items()}
    top = max(e, key=e.get)
    s["fala"] = top if e[top] / tot >= 0.58 else "?"
json.dump(d, open(tj, "w"), ensure_ascii=False, indent=1)
for s in d["segmentos"]: print(f"{s['inicio']:6.2f} {s['fala']:8} {s['movimento']}  {s['texto'][:60]}")
