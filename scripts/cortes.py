#!/usr/bin/env python3
"""Lista de cortes (EDL) v02: as pausas vêm do SOM REAL (nível a cada 10 ms), não só da transcrição
(o alinhamento às vezes estica a última palavra e esconde pausas entre takes).
Uso: cortes.py <pasta> <saida.json> [--alvo_h 0.20] [--alvo_v 0.15]
- Pausa = trecho sem fala (< -50 dB) com pelo menos MIN s, sem nenhum início de palavra lá dentro.
  Estalidos curtos (< 0,15 s) dentro da pausa contam como pausa.
- Cada pausa fica com ALVO s (metade antes, metade depois). Pausas originais >= 1,0 s = mudança de take (transição)."""
import comum
import sys, json, numpy as np, wave
P, OUT = sys.argv[1], sys.argv[2]
arg = lambda n, d: float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
ALVO = {"h": arg("--alvo_h", 0.20), "v": arg("--alvo_v", 0.15)}
MIN, SIL, BLIP, TAKE = 0.28, -50, 0.25, 1.0
d = json.load(open(f"{P}/_CLAUDE/transcricao.json")); est = json.load(open(f"{P}/_CLAUDE/projeto.json"))
dur = est["ficheiros"][0]["duracao"]
w = wave.open(f"{P}/_CLAUDE/audio/cam01_16k.wav"); A = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
N = len(A) // 160; DB = 20 * np.log10(np.sqrt((A[:N * 160].reshape(N, 160) ** 2).mean(1)) + 1e-9)
inicios = sorted(wd["i"] for s in d["segmentos"] for wd in s["palavras"] if wd.get("i") is not None)
fim_fala = next(s for s in d["segmentos"] if s["texto"].startswith("Até já"))["palavras"][-1]["f"]
prim = inicios[0]
# trechos silenciosos, juntando os separados por estalidos curtos
quiet = DB < SIL; runs = []; i = 0
while i < N:
    if quiet[i]:
        j = i
        while j < N and quiet[j]: j += 1
        runs.append([i / 100, j / 100]); i = j
    else: i += 1
fund = []
for r in runs:
    if fund and r[0] - fund[-1][1] <= BLIP: fund[-1][1] = r[1]
    else: fund.append(r)
pausas = [(a, b) for a, b in fund if b - a >= MIN and a > prim and b < fim_fala + 0.05 and not any(a + 0.03 < s < b - 0.03 for s in inicios)]
CP = est.get("cortes_do_pedro_s", [])      # cortes que já vêm feitos na gravação: a junção cai exatamente aí
if CP:
    fund2 = []
    for x in CP:
        perto = [p for p in pausas if p[0] - .1 <= x <= p[1] + .1]
        if perto: continue
        fund2.append((x, x))                # corte sem pausa: junção seca
    pausas = sorted(pausas + fund2)
def edl(k):
    minimo = {"h": arg('--min_h', MIN), "v": arg('--min_v', MIN)}[k]      # pausas menores ficam como estão (tirar 0,1 s só dá um salto na imagem)
    alvo = ALVO[k]; keep, cur, takes = [], max(0, prim - 0.25), []
    for a, b in pausas:
        x = next((x for x in CP if a - .1 <= x <= b + .1), None)
        if (b - a <= alvo or b - a < minimo) and x is None: continue
        s0, e0 = min(a + alvo / 2, (a + b) / 2), max(b - alvo / 2, (a + b) / 2)
        if x is not None: s0, e0 = min(s0, x - 1 / 60), max(e0, x + 1 / 60)      # nunca mostrar um fotograma do outro take
        keep.append([round(cur, 3), round(s0, 3)]); cur = e0
        if x is not None or (not CP and b - a >= TAKE): takes.append(len(keep))      # a junção depois do bloco n é mudança de take
    keep.append([round(cur, 3), round(min(dur, fim_fala + (0.6 if k == "h" else 0.45)), 3)])
    cs = [{"id": f"c{i+1:02d}", "inicio": x, "fim": y} for i, (x, y) in enumerate(keep)]
    for n in takes: cs[n - 1]["take_depois"] = True
    return cs
r = {"versao": "v02", "nota": "tempos da origem (cam01); take_depois = transição na junção seguinte", "h": edl("h"), "v": edl("v")}
for k in ("h", "v"): r[f"duracao_{k}"] = round(sum(c["fim"] - c["inicio"] for c in r[k]), 2)
json.dump(r, open(OUT, "w"), indent=1)
for a, b in pausas: print("  pausa", round(a, 2), round(b, 2))
print("pausas:", len(pausas), "| takes:", [ (round(a,2), round(b,2)) for a, b in pausas if b - a >= TAKE])
print({k: (len(r[k]), r[f"duracao_{k}"]) for k in ("h", "v")})
