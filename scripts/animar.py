#!/usr/bin/env python3
"""Prepara e grava as animações do plano, com tempos convertidos da origem para o tempo do corte.
Uso: animar.py <pasta> <h|v> [ids separados por vírgula] [--amostra]"""
import sys, json, subprocess, os
P, K = sys.argv[1], sys.argv[2]
ids = sys.argv[3].split(",") if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
amostra = "--amostra" in sys.argv
plano = json.load(open(f"{P}/_CLAUDE/animacoes_plano_v01.json")); edl = json.load(open(f"{P}/_CLAUDE/cortes_v01.json"))[K]
FPS = 30
def mapa(t):  # tempo da origem -> tempo de saída (cortes); dentro de um buraco cola ao início do bloco seguinte
    acc = 0
    for c in edl:
        if t < c["inicio"]: return acc
        if t <= c["fim"]: return acc + t - c["inicio"]
        acc += c["fim"] - c["inicio"]
    return acc
fim_total = sum(c["fim"] - c["inicio"] for c in edl)
jobs = []
for a in plano["animacoes"]:
    if ids and a["id"] not in ids: continue
    i0 = mapa(a["ini"]); i1 = mapa(a["fim"]) if a["id"] != "mo19" else mapa(a["ini"]) + 3.0
    dur = round(i1 - i0, 3)
    ev = [round(mapa(s) - i0, 3) for s in a.get("sons", [])]
    out = f"{P}/_CLAUDE/animacoes/{a['id']}_{K}_v01"
    j = {"id": a["id"], "fmt": K, "dur": dur, "ev": ev, "fps": FPS, "out": out, "inicio_saida": round(i0, 3)}
    if amostra:
        n = round(dur * FPS); j["frames"] = sorted({min(n - 1, round(t * FPS) + 8) for t in ev} | {12, n // 2, n - 12}); j["out"] = out + "_amostra"
    jobs.append(j)
jp = f"{P}/_CLAUDE/animacoes/jobs_{K}.json"; os.makedirs(os.path.dirname(jp), exist_ok=True); json.dump(jobs, open(jp, "w"), indent=1)
subprocess.run(["node", "/home/user/skalla-edicao/motion/render.js", jp, "3"], check=True)
