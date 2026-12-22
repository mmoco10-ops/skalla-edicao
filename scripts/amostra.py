#!/usr/bin/env python3
"""Amostra de estilo: cenário com luz animada + camada de trás (títulos/3D) + pessoas + legendas.
Uso: amostra.py <pasta_amostra> <h|v> <pasta_png> <saida.mp4> [--quadros 40,85 pasta]"""
import os, sys, re, subprocess, numpy as np, cv2
A, K, PNG, OUT = sys.argv[1:5]; H = K == "h"; W, HH = (1920, 1080) if H else (1080, 1920); FPS, N = 30, 758; SW, SH = 1920, 1080
SO = [int(x) for x in sys.argv[6].split(",")] if "--quadros" in sys.argv else None
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "montar.py")).read()
exec(src[src.index("CLARO = float"):src.index("def compor(")])                     # mesma correção de cor do vídeo final
_g = np.array([1.0, 1.01, 1.04], np.float32)      # esta gravação já tem luz neutra
LM = [[0, 856], [40, 841], [100, 834], [480, 836], [1060, 842], [1640, 855], [1920, 861]]
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
MESA = np.clip((yy - np.interp(xx, [q[0] for q in LM], [q[1] for q in LM]) + 3) / 6, 0, 1)[..., None]
S0, CX, DY = (1.0, 960, 90) if H else (1.05, 988, 0)                              # tamanho das pessoas, centro na gravação, descida
def lugar(z):
    s = S0 * z; ty = HH + DY - SH * s if not H else DY + (SH * 1.0 - SH * s) * .8
    return np.array([[s, 0, W / 2 - CX * s], [0, s, ty]], np.float32)
def cenario():
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32); bg = np.zeros((HH, W, 3), np.float32) + np.array([13, 11, 25], np.float32) / 255
    yb = 930 + DY if H else 1720; f = W / 1920 if H else .75; alt = 330 if H else 480
    def sobe(cx, cor, forca, larg, abre, alt):
        d = np.clip(yb - y, 0, None); lg = (larg + abre * d) * f
        return (np.exp(-((x - cx) ** 2) / (2 * lg ** 2)) * np.exp(-d / alt))[..., None] * np.array(cor, np.float32) / 255 * forca
    bg += sobe(W * .104, (158, 66, 246), 2.1, 190, .36, alt) + sobe(W * .896, (48, 92, 255), 2.1, 190, .36, alt) + sobe(W / 2, (104, 80, 250), 1.0, 300, .22, alt)
    return bg, np.random.default_rng(3).normal(0, 1.1 / 255, (HH, W, 1)).astype(np.float32)
BG, GR = cenario()
def luz(t): return float(np.interp(t, [0, 2.5, 7.0, 10.6, 10.78, 11.1, 12.0, 26], [.9, .8, .42, .16, 1.75, 1.3, 1.0, 1.0]))
def zoom(t):
    if t < 7.12: return 1 + .035 * t / 7.12
    if t < 11.98: return 1.05 + .03 * (t - 7.12) / 4.9
    if t < 16.82: return 1 + .03 * (t - 11.98) / 4.8
    return 1.02 + .035 * (t - 16.82) / 8.4
def pessoa(im, al):
    al2 = al[..., 0]; a = np.clip((cv2.GaussianBlur(al2, (0, 0), 1.0) - .22) / .7, 0, 1)[..., None] ** 1.15
    im = clarear(im); core = (al2 > .97).astype(np.float32)
    num = cv2.GaussianBlur(im * core[..., None], (0, 0), 5); den = cv2.GaussianBlur(core, (0, 0), 5)[..., None]
    F = np.where(den > .02, num / np.maximum(den, 1e-3), im); w = np.clip((a - .85) / .12, 0, 1); fg = im * w + F * (1 - w)
    fg[..., 1:2] = np.minimum(fg[..., 1:2], np.maximum(fg[..., 0:1], fg[..., 2:3]))
    return fg * (1 - MESA) + im * MESA, np.maximum(a, MESA)
def png(c, n):
    o = cv2.imread(f"{PNG}/{c}{n:04d}.png", cv2.IMREAD_UNCHANGED)
    if o is None: sys.exit(f"falta {c}{n}")
    if o.ndim == 2 or o.shape[2] == 3: return None if not o.any() else sys.exit("png sem alfa")
    return o[..., [2, 1, 0, 3]].astype(np.float32) / 255
def quadro(n, im, al):
    t = n / FPS; L = luz(t); fg, a = pessoa(im, al); M = lugar(zoom(t))
    fg = cv2.warpAffine(fg * a, M, (W, HH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); a = np.clip(cv2.warpAffine(a, M, (W, HH), flags=cv2.INTER_LINEAR), 0, 1)[..., None]
    bg = np.clip(1 - np.exp(-1.35 * BG * L) + GR, 0, 1); o = png("tras", n)
    if o is not None:
        peq = cv2.resize(a, (W // 4, HH // 4)); som = cv2.resize(cv2.GaussianBlur(peq, (0, 0), 7), (W, HH))[..., None]   # sombra das pessoas no título
        bg = bg * (1 - o[..., 3:]) + o[..., :3] * o[..., 3:] * (1 - .5 * som)
    g = min(1, .74 + .26 * min(L, 1)); frio = np.array([1, 1, 1], np.float32) * g + np.array([-.015, 0, .01], np.float32) * (1 - min(L, 1))
    fr = np.clip(fg, 0, 1) * frio + bg * (1 - a); f = png("frente", n)
    if f is not None: fr = fr * (1 - f[..., 3:]) + f[..., :3] * f[..., 3:]
    if t < .15: fr = fr * (.4 + .6 * t / .15)
    return (np.clip(fr, 0, 1) * 255 + .5).astype(np.uint8)
ler = lambda p, pix: subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", pix, "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
if SO:
    for n in SO:
        g = lambda p, pix: subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{n / FPS:.4f}", "-i", p, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", pix, "-"], capture_output=True).stdout
        v, al = g(f"{A}/base.mp4", "rgb24"), g(f"{A}/alfa.mkv", "gray")
        if len(al) < SW * SH: print("sem alfa", n); continue
        fr = quadro(n, np.frombuffer(v, np.uint8).reshape(SH, SW, 3).astype(np.float32) / 255, np.frombuffer(al, np.uint8).reshape(SH, SW, 1).astype(np.float32) / 255)
        cv2.imwrite(f"{PNG}/q{n:04d}.jpg", fr[..., ::-1])
    sys.exit()
pv, pa = ler(f"{A}/base.mp4", "rgb24"), ler(f"{A}/alfa.mkv", "gray")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-i", f"{A}/mix.wav", "-t", f"{N / FPS:.3f}", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for n in range(N):
    v, al = pv.stdout.read(SW * SH * 3), pa.stdout.read(SW * SH)
    if len(v) < SW * SH * 3 or len(al) < SW * SH: sys.exit(f"ERRO: leitura parou em {n}")
    enc.stdin.write(quadro(n, np.frombuffer(v, np.uint8).reshape(SH, SW, 3).astype(np.float32) / 255, np.frombuffer(al, np.uint8).reshape(SH, SW, 1).astype(np.float32) / 255).tobytes())
    if n % 100 == 0: print(K, n, flush=True)
enc.stdin.close(); enc.wait(); print("ok", OUT)
