#!/usr/bin/env python3
"""Montagem do vídeo completo (mesmo aspeto da amostra), em blocos independentes.
Uso: video.py <pasta final> <h|v> <saida.mp4> [n_processos] | video.py <pasta> <h|v> --quadros 40,85"""
import os, sys, json, subprocess, multiprocessing as mp, numpy as np
VER = os.environ.get("VER", ""); AQ = os.path.dirname(os.path.abspath(__file__)); F, K, OUT = sys.argv[1:4]; C = json.load(open(F + "/cfg.json")); SEG = C["seg"]; N = sum(b - a for a, b in SEG)
SRC = open(AQ + "/amostra.py").read(); argv = sys.argv; sys.argv = ["x", F, K, f"{F}/{K}", "x"]
exec(SRC[:SRC.index("ler = lambda")].replace("os.path.abspath(__file__)", "AQ+'/x'")); sys.argv = argv; F, K, OUT = argv[1:4]; N = sum(b - a for a, b in SEG); cv2.setNumThreads(1)
def s(x):
    o = 0
    for a, b in SEG:
        if x < a / 30: return o / 30
        if x < b / 30: return o / 30 + x - a / 30
        o += b - a
    return o / 30
LZ = [(0, .9), (2.5, .8), (7, .42), (10.6, .16), (10.78, 1.75), (11.1, 1.3), (12, 1)] + [(s(x), y) for x, y in [(18.9, 1), (20.4, .62), (22.8, .58), (24.6, .36), (25.42, .28), (25.56, 1.55), (25.95, 1.25), (26.7, 1),
    (50.9, 1), (51.12, .6), (51.24, 1.4), (51.8, 1), (79.5, 1), (83.12, .9), (83.28, 1.4), (83.9, 1), (95.3, .95), (95.5, 1.55), (96.1, 1.2), (97.2, 1.1)]]
def luz(t): return float(np.interp(t, [q[0] for q in LZ], [q[1] for q in LZ]))
ZB = {2: (1, .03), 3: (1.05, .012), 4: (1.02, .035), 5: (1, .035), 6: (1.045, .025), 7: (1, .05), 8: (1.045, .02), 9: (1, .04), 10: (1.05, .02), 11: (1, .025), 12: (1.045, .02), 13: (1.01, .02)}
z0 = zoom
def zoom(t):
    if t < 16.8 - 1e-6: return z0(t)
    o = 0
    for i, (a, b) in enumerate(SEG):
        if t < (o + b - a) / 30 - 1e-6: return ZB[i][0] + ZB[i][1] * (t - o / 30) / ((b - a) / 30)
        o += b - a
    return 1.03
_c = {}
_q = SRC[SRC.index("def quadro"):SRC.index("ler = lambda")].replace("bg = np.clip(1 - np.exp(-1.35 * BG * L) + GR, 0, 1)", "bg = fundo(L)")
def fundo(L):
    k = round(L, 3)
    if _c.get("k") != k: _c["k"] = k; _c["v"] = np.clip(1 - np.exp(-1.35 * BG * k) + GR, 0, 1)
    return _c["v"]
exec(_q)
if os.path.exists(F + "/parede.npz"):                                              # cabelo recortado fio a fio
    sys.path.insert(0, AQ); import cabelo
    CAB = cabelo.Cabelo(F + "/parede.npz"); _p0 = pessoa; ZC = (slice(cabelo.Y0, cabelo.Y1), slice(cabelo.X0, cabelo.X1))
    def pessoa(im, al):
        fg, a = _p0(im, al); f, an, p = CAB(im, al); fg[ZC] = clarear(f) * p + fg[ZC] * (1 - p); a[ZC] = an * p + a[ZC] * (1 - p); return fg, a
arr = lambda b, c: np.frombuffer(b, np.uint8).reshape(SH, SW, c).astype(np.float32) / 255
def cor(n, v):                                                                     # imagens com a cor corrigida (cor_chave.py)
    p = f"{F}/cor/{n:04d}.png"; return cv2.imread(p)[..., ::-1].tobytes() if os.path.exists(p) else v
def abrir(p, pix, a, n): return subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0, a / 30 - .001):.4f}", "-i", p, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE, bufsize=10 ** 7)
def bloco(ab):
    a, b = ab; o = f"{F}/blocos/{VER}{K}{a:04d}.mp4"
    if os.path.exists(o): return a
    pv, pa = abrir(F + "/base.mp4", "rgb24", a, b - a), abrir(F + "/alfa.mkv", "gray", a, b - a)
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", o + ".tmp.mp4"], stdin=subprocess.PIPE)
    for n in range(a, b):
        v, al = pv.stdout.read(SW * SH * 3), pa.stdout.read(SW * SH)
        if len(v) < SW * SH * 3 or len(al) < SW * SH: raise SystemExit(f"ERRO leitura {n}")
        e.stdin.write(quadro(n, arr(cor(n, v), 3), arr(al, 1)).tobytes())
    e.stdin.close()
    if e.wait(): raise SystemExit("ERRO ffmpeg")
    os.rename(o + ".tmp.mp4", o); print(K, "bloco", a, flush=True); return a
if __name__ == "__main__":
    if OUT == "--quadros":
        for n in map(int, sys.argv[4].split(",")):
            v, al = abrir(F + "/base.mp4", "rgb24", n, 1).stdout.read(), abrir(F + "/alfa.mkv", "gray", n, 1).stdout.read()
            cv2.imwrite(f"{F}/{K}/q{n:04d}.jpg", quadro(n, arr(cor(n, v), 3), arr(al, 1))[..., ::-1], [1, 93])
        sys.exit()
    os.makedirs(F + "/blocos", exist_ok=True); B = [(a, min(N, a + 100)) for a in range(0, N, 100)]
    with mp.get_context("fork").Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 3) as p: list(p.imap_unordered(bloco, B, chunksize=1))
    open(f"{F}/blocos/{VER}{K}.txt", "w").write("".join(f"file '{VER}{K}{a:04d}.mp4'\n" for a, _ in B))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{F}/blocos/{VER}{K}.txt", "-i", F + "/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{N / 30:.3f}", "-movflags", "+faststart", OUT], check=True); print("ok", OUT)
