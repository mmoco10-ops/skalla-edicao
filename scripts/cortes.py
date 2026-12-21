#!/usr/bin/env python3
"""Lista de cortes (EDL) a partir das pausas da transcrição, afinada pelo silêncio real do áudio.
Uso: cortes.py <pasta> <saida.json>
Regra: pausa maior que LIMITE fica com ALVO segundos (metade antes, metade depois), cortada dentro do silêncio real."""
import sys, json, re, subprocess
P, OUT = sys.argv[1], sys.argv[2]
d = json.load(open(f"{P}/_CLAUDE/transcricao.json")); est = json.load(open(f"{P}/_CLAUDE/projeto.json"))
dur = est["ficheiros"][0]["duracao"]
import numpy as np, wave
w = wave.open(f"{P}/_CLAUDE/audio/cam01_16k.wav"); A = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
N = len(A) // 160; DB = 20 * np.log10(np.sqrt((A[:N*160].reshape(N, 160) ** 2).mean(1)) + 1e-9)  # nível a cada 10 ms
SIL = -60
ws = [w for s in d["segmentos"] for w in s["palavras"] if w.get("i") is not None]
fim_fala = next(s for s in d["segmentos"] if s["texto"].startswith("Até já"))["palavras"][-1]["f"]
def real(a, b):
    """Silêncio real dentro da pausa: começa quando a cauda da palavra acaba (nível < SIL)
    e termina no último ponto < SIL antes da palavra seguinte. Se não houver, não corta."""
    i, j = int(a * 100), int(b * 100)
    # cauda da palavra: o alinhamento às vezes acaba cedo; som forte até 0,4 s depois ainda conta como palavra
    k = [x for x in range(i, min(j, i + 40)) if DB[x] > -45]
    if k: i = k[-1]
    while i < j and DB[i] >= SIL: i += 1
    while j > i and DB[j] >= SIL: j -= 1
    return (i / 100, j / 100) if j > i else (a, a)
def edl(limite, alvo, cauda):
    keep, cur = [], max(0, ws[0]["i"] - 0.30)
    for a, b in zip(ws, ws[1:]):
        if b["i"] > fim_fala: break
        if b["i"] - a["f"] > limite:
            s0, s1 = real(a["f"], b["i"])
            if s1 - s0 > alvo:
                keep.append([round(cur, 3), round(s0 + alvo / 2, 3)]); cur = s1 - alvo / 2
    keep.append([round(cur, 3), round(min(dur, fim_fala + cauda), 3)])
    return [{"id": f"c{i+1:02d}", "inicio": a, "fim": b} for i, (a, b) in enumerate(keep)]
r = {"versao": "v01", "nota": "tempos da origem (cam01)",
     "h": edl(0.70, 0.45, 0.9), "v": edl(0.45, 0.25, 0.6)}
for k in ("h", "v"): r[f"duracao_{k}"] = round(sum(c["fim"] - c["inicio"] for c in r[k]), 2)
json.dump(r, open(OUT, "w"), indent=1)
print({k: (len(r[k]), r[f"duracao_{k}"]) for k in ("h", "v")}); print(r["h"])
