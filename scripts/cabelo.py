"""Recorte fio a fio do cabelo, usando a parede reconstruída sem pessoas (parede.npz: P, falta).
Em cada ponto resolve I = a·F + (1-a)·P, com F = cor local do cabelo + t·(claro/escuro)."""
import numpy as np, cv2
X0, X1, Y0, Y1 = 1010, 1580, 90, 560                                   # zona da cabeça na gravação
g = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
def media(x, m, s): d = g(m, s)[..., None]; return g(x * m[..., None], s) / np.maximum(d, 1e-4), d
class Cabelo:
    def __init__(self, p):
        z = np.load(p); P = np.clip(z["P"], 0, 255).astype(np.uint8); f = z["falta"].astype(np.uint8)
        P = cv2.inpaint(P[Y0:Y1, X0:X1], cv2.dilate(f[Y0:Y1, X0:X1], el(2)), 5, cv2.INPAINT_TELEA)
        self.P = P.astype(np.float32) / 255
        y, x = np.mgrid[0:Y1 - Y0, 0:X1 - X0].astype(np.float32)
        self.peso = (np.clip(x / 30, 0, 1) * np.clip((X1 - X0 - x) / 30, 0, 1) * np.clip((Y1 - Y0 - y) / 70, 0, 1))[..., None]
    def __call__(self, im, al, fora=20, dentro=13):
        I = im[Y0:Y1, X0:X1]; a0 = al[Y0:Y1, X0:X1, 0]
        ext = cv2.dilate((a0 > .08).astype(np.uint8), el(fora)); nuc = cv2.erode((a0 > .97).astype(np.uint8), el(dentro))
        livre = (cv2.erode(1 - ext, el(3))).astype(np.float32)
        dif, d = media(I - self.P, livre, 25); P = np.clip(self.P + dif * np.clip(d * 5, 0, 1), 0, 1)   # acerta a luz do momento
        y = g(I @ np.array([.2126, .7152, .0722], np.float32), 2); hb = nuc * np.clip((.50 - y) / .08, 0, 1).astype(np.float32)   # só cabelo: a pele (clara) não conta
        m, _ = media(I, hb, 9); m2, _ = media(I, hb, 30); d9 = np.clip(g(hb, 9)[..., None] * 20, 0, 1); m = m * d9 + m2 * (1 - d9)
        J = cv2.bilateralFilter(I, 5, .05, 1.5)
        u = np.array([.68, .56, .47], np.float32); u /= np.linalg.norm(u); v = m - P; r = J - P; lam = .03
        vv = (v * v).sum(2) + 1e-4; uu = 1 + lam; uv = v @ u; ru = r @ u; rv = (r * v).sum(2)
        a = (rv * uu - ru * uv) / np.maximum(vv * uu - uv * uv, 1e-4)
        a = np.clip((a - .10) / .74, 0, 1)
        esc = 1 - (J / np.maximum(P, .04)).min(2); a = np.maximum(a, np.clip((esc - .34) / .36, 0, 1))      # mais escuro do que a parede = há cabelo à frente
        a = np.maximum(a, cv2.morphologyEx(a.astype(np.float32), cv2.MORPH_CLOSE, el(3)) * .9 * np.clip(g(a0, 2) * 2 - .6, 0, 1)); a = g(a.astype(np.float32), .75)   # tapa furinhos e acalma o cintilar
        k = g(cv2.erode((a0 > .97).astype(np.uint8), el(4)).astype(np.float32), 2.2); k = np.clip((k - .25) / .6, 0, 1)   # miolo sempre cheio
        a = np.maximum(a, k); a *= np.clip(g(ext.astype(np.float32), 4) * 2 - 1, 0, 1)
        a = a[..., None]; F = np.clip((I - (1 - a) * P) / np.maximum(a, .15), 0, 1); w = np.clip((a - .3) / .6, 0, 1)
        F = F * w + m * (1 - w); F[..., 1:2] = np.minimum(F[..., 1:2], F[..., 0:1] * np.clip(m[..., 1:2] / np.maximum(m[..., 0:1], .02) * 1.03, .7, .97) + np.clip(k[..., None] * 2 - 1, 0, 1) * 9)   # sem verde nos fios
        return F, a, self.peso
