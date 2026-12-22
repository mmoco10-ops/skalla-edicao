#!/usr/bin/env python3
"""Som do vídeo completo: voz + efeitos sintetizados (sem música). Uso: video_som.py <pasta final> ; tempos na gravação, convertidos pelo cfg."""
import sys, os, json, wave, numpy as np
F = sys.argv[1]; SR = 48000; C = json.load(open(F + "/cfg.json")); D = C["dur"]
t0 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "som.py")).read(); exec(t0[t0.index("rng = "):t0.index("LIB = ")])
t1 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "amostra_som.py")).read(); exec(t1[t1.index("def boom"):t1.index("w = wave")])
def s(x):
    o = 0
    for a, b in C["seg"]:
        if x < a / 30: return o / 30
        if x < b / 30: return o / 30 + x - a / 30
        o += b - a
    return o / 30
def bloco(): n = int(.16 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 190 * t) + .5 * np.sin(2 * np.pi * 420 * t) + rng.normal(0, .25, n)) * env(n, .001, .03)
w = wave.open(f"{F}/voz.wav"); V = np.frombuffer(w.readframes(10 ** 9), np.int16).reshape(-1, 2).astype(np.float32) / 32768
M = np.zeros((int(D * SR), 2), np.float32); M[:min(len(V), len(M))] += V[:len(M)]
def poe(y, t, g, pan=0.):
    i = int(max(t, 0) * SR); y = y[:max(0, len(M) - i)] * g; M[i:i + len(y), 0] += y * (1 - pan); M[i:i + len(y), 1] += y * (1 + pan)
src = t1[t1.index("poe(whoosh(.5), .05"):t1.index("M[-int(")].splitlines(); o0 = [i for i, l in enumerate(src) if l.startswith("for t, p in ((16.9")][0]
exec("\n".join(src[:o0]))                                                        # cenas 1 a 3, iguais à amostra
_p = poe; poe = lambda y, t, g, pan=0.: _p(y, t + 247 / 30, g, pan); exec("\n".join(src[o0:])); poe = _p   # ecrãs e "lugar"
P = lambda y, x, g, pan=0.: poe(y, s(x), g, pan)
def gig(x, f=.3): P(whoosh(.4), x - .08, .14); P(boom(.9), x + .06, f)
# dominó
P(whoosh(.4), 17.75, .1); P(erro(), 18.97, .09, -.4)
for i in range(9): poe(bloco(), s(19.55) + .3 + i * .085, .2, -.5 + i * .12)
gig(20.38)
P(whoosh(.4), 21.3, .1); gig(22.8, .22)
for i, x in enumerate(np.cumsum([0] + [max(.055, .26 - .022 * k) for k in range(12)])): P(tick(), 23.0 + x, .13, .35)
P(sobe(.9), 24.55, .12); gig(25.47, .42); P(brilho(), 25.6, .12)
# escrita
P(whoosh(.35), 35.25, .1)
for i in range(16): P(tecla(), 35.57 + i * .047, .13)
P(click(), 36.42, .24); P(sino(), 36.52, .13)
# mensagens e cubo
P(whoosh(.4), 37.2, .12, -.4)
for x in (37.75, 38.3, 38.85): P(pop(760, 420), x + .05, .17, -.4)
P(whoosh(.3), 39.28, .12, .4); P(erro(), 39.5, .08, .4); P(whoosh(.4), 41.0, .1); P(whoosh(.5), 41.5, .17); P(boom(.7), 41.98, .28); P(brilho(), 42.02, .14); P(whoosh(.4), 42.67, .13)
for i in range(4): P(tick(), 43.08 + i * .13, .15, .35)
# publicar
P(whoosh(.35), 44.8, .1); P(click(), 45.7, .3); P(sino(), 46.47, .17)
for i in range(4): P(whoosh(.3), 47.2 + i * .13, .07, [-.5, -.3, .3, .5][i]); P(sino((1046.5 + 120 * i, 1568 + 120 * i), .4), 48.17 + i * .36, .12, [-.5, -.3, .3, .5][i])
# atenção, riscos
gig(51.15, .4); P(whoosh(.3), 52.0, .07); gig(52.97, .22); P(swipe(), 53.58, .2); P(boom(.4), 53.66, .2); gig(54.52, .22); P(swipe(), 54.96, .2); P(boom(.4), 55.04, .2)
P(whoosh(.5), 55.55, .13, -.4)
for x in (55.95, 56.75, 57.75): P(whoosh(.25), x, .07, .4); P(sino((1318.5, 1760), .4), x + .2, .12, .4)
# caminho
P(whoosh(.4), 59.45, .1); P(sino((1760, 2217), .7), 60.5, .17, -.4); P(whoosh(.6), 61.15, .08); P(erro(), 61.72, .09); P(whoosh(.7), 63.9, .09, .3); P(pop(), 64.57, .2, .4); P(brilho(), 64.6, .1, .4)
# equipas
for x in (66.76, 67.53, 68.36, 69.06): P(whoosh(.3), x - .03, .15); P(boom(.45), x + .1, .2)
gig(70.55, .36); P(brilho(), 70.75, .08)
# cartões
P(whoosh(.5), 71.65, .13)
for i in range(6): P(papel(), 74.2 + i * .12, .13, [-.4, .4][i > 2]); P(tick(), 74.4 + i * .12, .12, [-.4, .4][i > 2]); P(pop(700 + 70 * i, 420 + 50 * i), 77.87 + i * .1, .13, [-.4, .4][i > 2])
P(sino(), 78.5, .1)
gig(80.0, .34)
P(whoosh(.3), 82.1, .08); gig(83.2, .4); P(pop(520, 240, .14), 84.1, .26); P(brilho(), 84.15, .1); gig(84.95, .24); P(whoosh(.35), 85.0, .1); P(swipe(), 85.43, .18); P(boom(.35), 85.52, .16)
P(whoosh(.3), 86.7, .08); gig(87.15, .36)
for i in range(8): P(bloco(), 88.45 + .1 + i * .17 + .12, .2, -.4)
for x in (88.95, 89.55, 90.1): P(whoosh(.25), x, .07, .4); P(tick(), x + .35, .16, .4)
P(brilho(), 90.0, .08, -.3)
P(whoosh(.4), 91.05, .12); P(click(), 91.63, .32); P(brilho(), 91.75, .13); gig(94.15, .36); P(sobe(.9), 94.6, .1); gig(95.45, .46); P(brilho(), 95.6, .13)
M[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
pk = float(np.abs(M).max()); L = .86; X = np.abs(M).max(1); g = np.minimum(1, L / np.maximum(X, 1e-6)); n = 240      # limitador suave
g = np.array([v.min() for v in np.lib.stride_tricks.sliding_window_view(np.pad(g, (n, n), "edge"), 2 * n + 1)[::60]]); g = np.convolve(np.pad(g, (4, 4), "edge"), np.ones(9) / 9, "valid"); g = np.interp(np.arange(len(M)), np.arange(len(g)) * 60, g)
M = np.clip(M * g[:, None], -L, L)
o = wave.open(f"{F}/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M * 32767).astype(np.int16).tobytes()); o.close(); print("pico antes", round(pk, 2), "limitado", round(float((g < .99).mean() * 100), 2), "% do tempo")
