#!/usr/bin/env python3
"""Prepara e grava as animações do plano, com tempos convertidos da origem para o tempo do corte.
Uso: animar.py <pasta> <h|v> [ids separados por vírgula] [--amostra]"""
import sys, json, subprocess, os
P, K = sys.argv[1], sys.argv[2]
ids = sys.argv[3].split(",") if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else None
amostra = "--amostra" in sys.argv
plano = json.load(open(f"{P}/_CLAUDE/animacoes_plano_v01.json")); edl = json.load(open(f"{P}/_CLAUDE/cortes_atual.json"))[K]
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
    out = f"{P}/_CLAUDE/animacoes/{a['id']}_{K}_v02"
    j = {"id": a["id"], "fmt": K, "dur": dur, "ev": ev, "fps": FPS, "out": out, "inicio_saida": round(i0, 3)}
    if K == "h" and a.get("lado"):   # animação ao lado de quem fala (sem espaço entre as caras)
        z = {"esq": {"l": 60, "t": 50, "w": 440, "h": 530, "k": 1.2}, "dir": {"l": 1445, "t": 40, "w": 430, "h": 480, "k": 1.1}}[a["lado"]]
        z.update(a.get("zona", {})); j["zona"] = z
    if amostra:
        n = round(dur * FPS); j["frames"] = sorted({min(n - 1, round(t * FPS) + 8) for t in ev} | {12, n // 2, n - 12}); j["out"] = out + "_amostra"
    jobs.append(j)
jp = f"{P}/_CLAUDE/animacoes/jobs_{K}.json"; os.makedirs(os.path.dirname(jp), exist_ok=True)
tmp = jp.replace(".json", "_agora.json"); json.dump(jobs, open(tmp, "w"), indent=1)
if not amostra:  # a lista oficial junta o que foi gravado agora com o que já existia
    antigos = {j["id"]: j for j in json.load(open(jp))} if os.path.exists(jp) else {}
    for j in jobs: antigos[j["id"]] = j
    ordem = [a["id"] for a in plano["animacoes"]]
    json.dump([antigos[i] for i in ordem if i in antigos], open(jp, "w"), indent=1)
if "--so-lista" not in sys.argv:
    subprocess.run(["node", "/home/user/skalla-edicao/motion/render.js", tmp, os.environ.get("PAR", "3")], check=True)
