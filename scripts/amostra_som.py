#!/usr/bin/env python3
"""Som da amostra: voz + efeitos sintetizados (sem música). Uso: amostra_som.py <pasta_amostra>"""
import sys, os, wave, numpy as np
A = sys.argv[1]; SR = 48000
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "som.py")).read(); exec(s[s.index("rng = "):s.index("LIB = ")])
def boom(d=1.5): n = int(d * SR); t = np.arange(n) / SR; f = 42 + 70 * np.exp(-t / .07); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .42) * np.minimum(1, t / .004)
def sobe(d=1.6): n = int(d * SR); t = np.arange(n) / SR; y = whoosh(d); return y[:n] * (t / d) ** 2 + .25 * np.sin(2 * np.pi * np.cumsum(180 + 500 * (t / d) ** 2) / SR) * (t / d) ** 3
def papel(): n = int(.2 * SR); t = np.arange(n) / SR; y = np.diff(rng.normal(0, 1, n + 1)); return y / np.abs(y).max() * np.sin(np.pi * t / .2) ** 1.5
w = wave.open(f"{A}/voz.wav"); V = np.frombuffer(w.readframes(10 ** 9), np.int16).reshape(-1, 2).astype(np.float32) / 32768
M = np.zeros((int(25.4 * SR), 2), np.float32); M[:min(len(V), len(M))] += V[:len(M)]
def poe(y, t, g, pan=0.):
    i = int(max(t, 0) * SR); y = y[:len(M) - i] * g; M[i:i + len(y), 0] += y * (1 - pan); M[i:i + len(y), 1] += y * (1 + pan)
poe(whoosh(.5), .05, .22); poe(boom(.8), .32, .2)
for k, (t, p) in enumerate([(2.75, -.5), (3.0, .5), (3.25, -.5), (3.5, .5), (3.15, 0), (3.6, .3)]): poe(whoosh(.3), t - .05, .07, p); poe(pop(700 + 90 * k, 380 + 40 * k), t + .28, .17, p)
poe(erro(), 5.68, .09); poe(whoosh(.55), 6.75, .16)
poe(sobe(1.6), 9.12, .2); poe(boom(1.6), 10.72, .5); poe(brilho(), 10.75, .13)
poe(whoosh(.4), 11.75, .14); poe(pop(), 12.45, .16, -.5)
for t in (12.58, 12.98, 13.38, 14.43, 15.53): poe(papel(), t, .11, -.45)
for t in (13.72, 14.55, 15.65): poe(whoosh(.25), t - .15, .08, .5); poe(tick(), t + .22, .17, .5)
poe(whoosh(.5), 16.4, .16)
for t, p in ((16.9, 0), (17.1, -.5), (17.22, .5)): poe(whoosh(.4), t, .1, p); poe(pop(600, 300), t + .42, .12, p)
for t, p in ((19.4, 0), (20.45, -.3), (22.45, 0)): poe(whoosh(.3), t - .03, .11, p); poe(click(), t + .3, .1, p)
poe(whoosh(.45), 23.05, .17); poe(boom(1.3), 23.98, .38); poe(brilho(), 24.05, .1)
M[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
pk = np.abs(M).max(); M *= min(1, .93 / pk)
o = wave.open(f"{A}/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((M * 32767).astype(np.int16).tobytes()); o.close(); print("pico", round(float(pk), 2))
