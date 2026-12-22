"""Defeito do telemóvel: de 120 em 120 imagens a cor vem manchada numa só imagem. Troca a cor dela pela das
vizinhas (seguindo o movimento); o brilho fica igual. Uso: cor_chave.py <pasta final> -> cor/NNNN.png"""
import sys, os, json, subprocess, numpy as np, cv2
F = sys.argv[1]; SEG = json.load(open(F + "/cfg.json"))["seg"]; os.makedirs(F + "/cor", exist_ok=True); o = 0; Q = []
for a, b in SEG: Q += [(o + s - a, s > a, s < b - 1) for s in range(a, b) if s % 120 == 0 and s]; o += b - a
def ler(n): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, n / 30 - .001):.4f}", "-i", F + "/base.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE).stdout, np.uint8).reshape(1080, 1920, 3)
yc = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2YCrCb); gx, gy = np.meshgrid(np.arange(1920, dtype=np.float32), np.arange(1080, dtype=np.float32))
for n, ant, dep in Q:
    c = yc(ler(n)); L = []
    for m in [n - 1] * ant + [n + 1] * dep:
        v = yc(ler(m)); f = cv2.DISOpticalFlow_create(2).calc(c[..., 0], v[..., 0], None)
        L.append(cv2.remap(v[..., 1:], gx + f[..., 0], gy + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32))
    r = c.copy(); r[..., 1:] = np.mean(L, 0).round(); cv2.imwrite(f"{F}/cor/{n:04d}.png", cv2.cvtColor(r, cv2.COLOR_YCrCb2BGR), [16, 1])
print("ok", len(Q), [q[0] for q in Q])
