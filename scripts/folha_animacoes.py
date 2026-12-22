#!/usr/bin/env python3
"""Folha de verificação: amostras das animações por cima do vídeo (no formato h ou v).
Uso: folha_animacoes.py <pasta> <h|v> <saida.jpg> [ids]"""
import comum
import sys, json, glob, os, subprocess
from PIL import Image, ImageDraw
P, K, OUT = sys.argv[1:4]; ids = sys.argv[4].split(",") if len(sys.argv) > 4 else None
edl = json.load(open(f"{P}/_CLAUDE/cortes_atual.json"))[K]; jobs = json.load(open(f"{P}/_CLAUDE/animacoes/jobs_{K}.json"))
def origem(t):
    acc = 0
    for c in edl:
        d = c["fim"] - c["inicio"]
        if t <= acc + d: return c["inicio"] + t - acc
        acc += d
    return edl[-1]["fim"]
def frame(t, crop):
    p = f"/tmp/claude-0/s/477157322936/scratchpad/fr_{t:.3f}.png"
    vf = "crop=608:1080:656:0,scale=1080:1920" if crop else "null"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", comum.video(P), "-frames:v", "1", "-vf", vf, p], check=True)
    return Image.open(p).convert("RGBA")
tiles = []
for j in jobs:
    if ids and j["id"] not in ids: continue
    for f in sorted(glob.glob(j["out"] + "/*.png")):
        n = int(os.path.basename(f)[1:6]); t = j["inicio_saida"] + n / 30
        bg = frame(origem(t), K == "v"); ov = Image.open(f).convert("RGBA"); bg.alpha_composite(ov)
        w = 480 if K == "h" else 300; im = bg.convert("RGB").resize((w, int(w * bg.height / bg.width)))
        ImageDraw.Draw(im).text((6, 4), f"{j['id']} f{n}", fill=(255, 255, 0)); tiles.append(im)
cols = 4 if K == "h" else 6; w, h = tiles[0].size; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h))
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * w, (i // cols) * h))
sheet.save(OUT, quality=85); print(len(tiles), sheet.size)
