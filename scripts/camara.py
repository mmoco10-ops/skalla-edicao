#!/usr/bin/env python3
"""Planos de câmara por formato (tempo de saída).
H: zoom alternado 1.00 / 1.10 em cada bloco do corte, ancorado em cima (as cabeças nunca saem).
V: recorte 9:16 que segue quem fala (centro = mediana da cara dessa pessoa nesse trecho); 'ambos' = plano aberto.
Uso: camara.py <pasta>"""
import sys, json, numpy as np
P = sys.argv[1]; C = f"{P}/_CLAUDE"
edl = json.load(open(f"{C}/cortes_v01.json")); tr = json.load(open(f"{C}/transcricao.json")); ro = json.load(open(f"{C}/rostos.json"))
def mapa(t, e):
    acc = 0
    for c in e:
        if t < c["inicio"]: return acc
        if t <= c["fim"]: return acc + t - c["inicio"]
        acc += c["fim"] - c["inicio"]
    return acc
def face(n, a, b):
    r = ro[n]; i0, i1 = int(a / r["dt"]), max(int(a / r["dt"]) + 1, int(b / r["dt"]))
    return float(np.median(r["cx"][i0:i1])), float(np.median(r["cy"][i0:i1]))
out = {}
# horizontal
e = edl["h"]; acc = 0; planos = []
for i, c in enumerate(e):
    d = c["fim"] - c["inicio"]; planos.append({"ini": round(acc, 3), "fim": round(acc + d, 3), "zoom": 1.0 if i % 2 == 0 else 1.10, "ancora": "topo-centro"}); acc += d
out["h"] = planos
# vertical: um plano por segmento de fala, desde o início desse segmento até ao início do seguinte
e = edl["v"]; segs = [s for s in tr["segmentos"] if s["inicio"] < e[-1]["fim"]]; pl = []
for j, s in enumerate(segs):
    a = 0 if j == 0 else mapa(s["inicio"] - 0.12, e)
    b = mapa(segs[j + 1]["inicio"] - 0.12, e) if j + 1 < len(segs) else sum(c["fim"] - c["inicio"] for c in e)
    if s["fala"] in ("Pedro", "Mariana"):
        cx, cy = face(s["fala"], s["inicio"], s["fim"]); pl.append({"ini": round(a, 3), "fim": round(b, 3), "tipo": "segue", "quem": s["fala"], "cx": round(cx), "cy": round(cy)})
    else:
        pl.append({"ini": round(a, 3), "fim": round(b, 3), "tipo": "aberto"})
# juntar planos seguidos da mesma pessoa
m = []
for p in pl:
    if m and p.get("quem") and m[-1].get("quem") == p["quem"]: m[-1]["fim"] = p["fim"]; m[-1]["cx"] = round((m[-1]["cx"] + p["cx"]) / 2)
    else: m.append(p)
for i, p in enumerate(m): p["zoom"] = 1.055 if i % 2 == 0 else 1.12
out["v"] = m
json.dump(out, open(f"{C}/camara_v01.json", "w"), indent=1)
print(len(out["h"]), "planos H;", len(out["v"]), "planos V:", [(p["ini"], p.get("quem", "aberto")) for p in out["v"]])
