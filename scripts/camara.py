#!/usr/bin/env python3
"""Planos de câmara v02 (tempo de saída), em coordenadas da imagem de origem (x0/y0 podem ser negativos:
o palco tem fundo sintético à volta, por isso a câmara pode deixar folga por cima das cabeças).
REGRA: a cabeça nunca é cortada — y0 fica sempre com folga acima do topo do cabelo
(topo medido no recorte; se o cabelo toca no topo da gravação, conta com o cabelo reconstruído, CAP px).
H: dinâmica — plano aberto, plano médio, grande plano de quem fala (z 1.4), passagens deslizadas.
   Durante animações do meio no grande plano, a animação passa para o lado livre (anim_dx em montar.py).
V: segue quem fala (recorte 9:16), passagem deslizada quando muda quem fala; 'ambos' = plano aberto.
Uso: camara.py <pasta>"""
import comum
import sys, json, os, subprocess, numpy as np
P = sys.argv[1]; C = f"{P}/_CLAUDE"; SW, SH = 1920, 1080
PADX, PADY, CAP = 200, 160, 40          # palco: margem de fundo sintético; altura máxima do cabelo reconstruído
edl_all = json.load(open(f"{C}/cortes_atual.json")); tr = json.load(open(f"{C}/transcricao.json"))
ro = json.load(open(f"{C}/rostos.json")); plano = json.load(open(f"{C}/animacoes_plano_v01.json"))["animacoes"]
# ---- topo do cabelo (cache) ----
tp = f"{C}/topos.json"
if not os.path.exists(tp):
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", comum.alfa(P), "-vf", "fps=4", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    T = {"Pedro": [], "Mariana": [], "dt": 0.25}
    while True:
        b = pr.stdout.read(SW * SH)
        if len(b) < SW * SH: break
        a = np.frombuffer(b, np.uint8).reshape(SH, SW)
        for n, (x0, x1) in (("Pedro", (300, 960)), ("Mariana", (960, 1700))):
            rows = np.where((a[:, x0:x1] > 128).sum(1) > 3)[0]; T[n].append(int(rows[0]) if len(rows) else 200)
    json.dump(T, open(tp, "w"))
TOP = json.load(open(tp))
def mapa(t, e):
    acc = 0
    for c in e:
        if t < c["inicio"]: return acc
        if t <= c["fim"]: return acc + t - c["inicio"]
        acc += c["fim"] - c["inicio"]
    return acc
def origem(t, e):
    acc = 0
    for c in e:
        d = c["fim"] - c["inicio"]
        if t <= acc + d: return c["inicio"] + t - acc
        acc += d
    return e[-1]["fim"]
def topo(quem, a, b, e):
    """topo efetivo do cabelo (origem) entre os tempos de saída a..b"""
    v = []
    for t in np.arange(a, b + 1e-3, 0.25):
        i = min(int(origem(t, e) / TOP["dt"]), len(TOP[quem]) - 1); v.append(TOP[quem][i])
    return min(v) if v else 0
def face(n, a, b, e):
    r = ro[n]; o0, o1 = origem(a, e), origem(b, e); i0, i1 = int(o0 / r["dt"]), max(int(o0 / r["dt"]) + 1, int(o1 / r["dt"]))
    return float(np.median(r["cx"][i0:i1]))

def ext(n, a, b, e, lado):
    """limite horizontal da cabeça (cara + cabelo) de n entre a..b: lado +1 = direita, -1 = esquerda"""
    r = ro[n]; o0, o1 = origem(a, e), origem(b, e); i0, i1 = int(o0 / r["dt"]), max(int(o0 / r["dt"]) + 1, int(o1 / r["dt"]))
    cx = np.array(r["cx"][i0:i1], float); w = np.array(r["w"][i0:i1], float); k = 0.85
    return float(np.max(cx + k * w)) if lado > 0 else float(np.min(cx - k * w))

def construir(K):
    e = edl_all[K]; total = sum(c["fim"] - c["inicio"] for c in e)
    juncoes = []; acc = 0
    for c in e:
        acc += c["fim"] - c["inicio"]
        if c.get("take_depois"): juncoes.append(round(acc, 3))
    blocos = []
    for s in tr["segmentos"]:
        a, b = mapa(s["inicio"] - 0.1, e), mapa(s["fim"], e)
        if b - a < 0.05: continue
        q = s["fala"] if s["fala"] in ("Pedro", "Mariana") else "ambos"
        if blocos and blocos[-1][2] == q and a - blocos[-1][1] < 0.6: blocos[-1][1] = b
        else: blocos.append([a, b, q])
    cortes = sorted(set([0.0] + juncoes + [total]))
    pedacos = []
    for k in range(len(cortes) - 1):
        A, B = cortes[k], cortes[k + 1]; dentro = [[max(a, A), min(b, B), q] for a, b, q in blocos if min(b, B) - max(a, A) > 0.05]
        if not dentro: dentro = [[A, B, "ambos"]]
        dentro[0][0] = A; dentro[-1][1] = B
        for i in range(len(dentro) - 1): m = (dentro[i][1] + dentro[i + 1][0]) / 2; dentro[i][1] = m; dentro[i + 1][0] = m
        for i, d in enumerate(dentro): pedacos.append(d + [i == 0])
    shots = []; n = 0
    def add(a, b, tipo, quem, trans):
        if b - a < 0.05: return
        shots.append({"ini": round(a, 3), "fim": round(b, 3), "tipo": tipo, "quem": quem, "trans": trans})
    for a, b, q, novo_take in pedacos:
        t0 = "take" if novo_take and a > 0 else ("corte" if not shots else "desliza")
        if K == "h":
            if q == "ambos": add(a, b, "aberto", None, t0); continue
            L = b - a; n += 1
            if L > 7.5:
                add(a, a + L * .3, "aberto" if n % 2 else "fecha", q, t0); add(a + L * .3, a + L * .7, "fecha" if n % 2 else "aberto", q, "desliza"); add(a + L * .7, b, "medio", q, "corte")
            elif L > 3.6:
                add(a, a + L * .4, "aberto" if n % 2 else "medio", q, t0); add(a + L * .4, b, "fecha", q, "desliza" if n % 2 else "corte")
            else:
                add(a, b, "fecha" if n % 2 else "medio", q, t0)
        else:
            add(a, b, "aberto" if q == "ambos" else "segue", None if q == "ambos" else q, t0)
    sobre = [(mapa(a["ini"], e), mapa(a["fim"], e)) for a in plano if a["tipo"] == "sobreposicao"]
    if K == "h":                                 # plano médio por baixo de animação do meio: a coluna tapava a cara -> aberto
        for s in shots:
            if s["tipo"] == "medio" and not any(a.get("lado") for a in plano) and any(s["ini"] < b + .3 and s["fim"] > a - .3 for a, b in sobre): s["tipo"] = "aberto"
    LADO = [(mapa(a["ini"], e), mapa(a["fim"], e), a["lado"]) for a in plano if a.get("lado")]
    j = 0                                        # planos muito curtos (< 0,6 s) juntam-se ao seguinte
    while j < len(shots) - 1:
        if shots[j]["fim"] - shots[j]["ini"] < 0.6:
            shots[j + 1]["ini"] = shots[j]["ini"]; shots[j + 1]["trans"] = shots[j]["trans"]; del shots[j]
        else: j += 1
    for i, s in enumerate(shots):
        a, b, q = s["ini"], s["fim"], s["quem"]
        if K == "h":
            z = {"aberto": 1.0, "medio": 1.06, "fecha": 1.13}[s["tipo"]]      # zoom suave (o Pedro não quer zoom agressivo)
            cw, ch = SW / z, SH / z
            pd_l = ext("Pedro", a, b, e, -1); mr_r = ext("Mariana", a, b, e, +1)
            if s["tipo"] == "aberto": cx = SW / 2
            else:                              # os dois sempre inteiros, mais perto de quem fala
                L, R = pd_l - 50, mr_r + 50; lo, hi = R - cw, L
                f = {"medio": .25, "fecha": .05}[s["tipo"]]; f = f if q == "Pedro" else 1 - f
                x0 = lo + f * (hi - lo) if hi >= lo else (L + R) / 2 - cw / 2; cx = x0 + cw / 2
            quem_vis = ("Pedro", "Mariana")
            folga = 70 / z                       # 70 px no ecrã
        else:
            if s["tipo"] == "aberto": s.update({"x0": 0, "y0": 0, "cw": SW, "ch": SH, "anim_dx": 0}); continue
            ch = 1080 if i % 2 == 0 else 1020; cw = ch * 9 / 16
            cx = face(q, a, b, e); quem_vis = (q,)
            folga = 80 * ch / 1920               # 80 px no ecrã
        lado = None
        if K == "h":                             # deixa livre a parede do lado onde está a animação
            q_l = {l: sum(max(0, min(b, y) - max(a, x)) for x, y, m in LADO if m == l) for l in ("esq", "dir")}
            if max(q_l.values()) > .1:
                if min(q_l.values()) > .4: z = 1.0; cw, ch = SW, SH; cx = SW / 2; folga = 70; s["tipo"] = "aberto"
                else: lado = max(q_l, key=q_l.get); cx = cw / 2 if lado == "esq" else SW - cw / 2
        topos = [topo(p, a, b, e) for p in quem_vis]
        if min(topos) <= 3: y0 = 0.0       # o cabelo toca no topo da gravação: o quadro fica no topo original (nunca se inventa cabelo)
        else: y0 = max(-PADY + 2, min(min(topos) - folga, SH - ch))
        x0 = min(max(cx - cw / 2, 0), SW - cw)          # nunca fora da gravação (a mesa é da gravação)
        s.update({"x0": round(x0, 1), "y0": round(y0, 1), "cw": round(cw, 1), "ch": round(ch, 1)})
        # a coluna da animação do meio (765..1115 no ecrã) fica sempre a meio entre as duas caras
        if K == "v": s["anim_dx"] = 0
        else:
            mid = ((face("Pedro", a, b, e) + face("Mariana", a, b, e)) / 2 - x0) * z; s["anim_dx"] = round(mid - 940)
    dirs = []                                    # direção do deslize em cada junção: +1 = a câmara vai para a direita
    for k, tj in enumerate(juncoes):
        ant = [s for s in shots if s["ini"] < tj - 1e-3][-1]; nov = [s for s in shots if s["ini"] >= tj - 1e-3][0]
        ca, cn = ant["x0"] + ant["cw"] / 2, nov["x0"] + nov["cw"] / 2
        dirs.append(1 if cn > ca + 20 else (-1 if cn < ca - 20 else (1 if k % 2 == 0 else -1)))
    return {"planos": shots, "juncoes": juncoes, "dirs": dirs, "pad": [PADX, PADY], "cap": CAP}

out = {"h": construir("h"), "v": construir("v")}
json.dump(out, open(f"{C}/camara_v02.json", "w"), indent=1)
for k in ("h", "v"):
    print(k, len(out[k]["planos"]), "planos; junções", out[k]["juncoes"])
    print("  ", [(p["ini"], p["tipo"], (p["quem"] or "")[:1], p["trans"][:3], p.get("y0")) for p in out[k]["planos"]])
