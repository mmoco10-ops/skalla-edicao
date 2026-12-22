#!/usr/bin/env python3
"""Blocos de legenda (até 3 palavras, uma linha) em tempo de saída, com palavra-chave e visibilidade.
Uso: legendas.py <pasta> <h|v>  -> _CLAUDE/legendas_<k>_v02.json"""
import sys, json, re
P, K = sys.argv[1], sys.argv[2]; C = f"{P}/_CLAUDE"
edl = json.load(open(f"{C}/cortes_atual.json"))[K]; tr = json.load(open(f"{C}/transcricao.json"))
plano = {a["id"]: a for a in json.load(open(f"{C}/animacoes_plano_v01.json"))["animacoes"]}
jobs = json.load(open(f"{C}/animacoes/jobs_{K}.json"))
fim_corte = sum(c["fim"] - c["inicio"] for c in edl)
def mapa(t):
    acc = 0
    for c in edl:
        if t < c["inicio"]: return None
        if t <= c["fim"]: return acc + t - c["inicio"]
        acc += c["fim"] - c["inicio"]
    return None
CHAVES = ["skalla", "whatsapp", "escalas", "escala", "voluntários", "voluntário", "inteligência", "artificial", "servir", "simples", "lembretes", "conflitos", "calendário",
          "30", "dias", "gratuitamente", "cartão", "configurar", "louvor", "crianças", "multimédia", "receção", "recepção", "toque", "publica", "sozinho", "botão", "mensagens", "simplificar", "igreja"]
FUNC = {"a","o","as","os","à","de","da","do","das","dos","e","que","na","no","nas","nos","em","por","para","uma","um","com","sem","se","ao","nem","é"}
CORRIGE = {"recepção": "receção", "Scala": "Skalla", "Escala": "Skalla"}
CORRIGE.update(json.load(open(f"{C}/projeto.json")).get("montagem", {}).get("corrige", {}))
palavras = []
for s in tr["segmentos"]:
    if s["texto"].startswith("Boa"): continue
    for w in s["palavras"]:
        if w.get("i") is None: continue
        a, b = mapa(w["i"]), mapa(w["f"])
        if a is None or b is None: continue
        palavras.append({"p": CORRIGE.get(w["p"].strip(".,?!"), None) and w["p"].replace(w["p"].strip(".,?!"), CORRIGE[w["p"].strip(".,?!")]) or w["p"], "i": a, "f": b, "quem": s["fala"]})
blocos, cur = [], []
def fecha():
    global cur
    if cur: blocos.append(cur); cur = []
for i, w in enumerate(palavras):
    if cur and (w["i"] - cur[-1]["f"] > 0.28 or w["quem"] != cur[-1]["quem"]): fecha()
    cur.append(w)
    nxt = palavras[i + 1] if i + 1 < len(palavras) else None
    if len(cur) == 3 and cur[-1]["p"].lower() in FUNC and not re.search(r"[.,?!:]$", cur[-1]["p"]):
        ultima = cur.pop(); fecha(); cur.append(ultima); continue
    if len(cur) == 3 or re.search(r"[.,?!:]$", w["p"]) or (len(cur) == 2 and nxt and len(nxt["p"]) > 10): fecha()
fecha()
# esconder enquanto há frase-chave/ecrã inteiro (e no vertical também sobreposições)
esc = []
for j in jobs:
    tp = plano[j["id"]]["tipo"]
    if tp in ("frase", "ecra_inteiro"): esc.append((j["inicio_saida"], j["inicio_saida"] + j["dur"]))
out = []
for n, b in enumerate(blocos):
    ini, fim = b[0]["i"] - 0.05, b[-1]["f"] + 0.12
    if n + 1 < len(blocos): fim = min(fim + 0.25, blocos[n + 1][0]["i"] - 0.05)
    fim = min(fim, b[-1]["i"] + 0.9)          # o alinhamento às vezes estica a última palavra
    for a, z in esc:                          # nunca por cima de frase-chave ou ecrã inteiro
        if ini < z + 0.05 and fim > a - 0.05:
            if ini < a: fim = min(fim, a - 0.05)
            else: ini = max(ini, z + 0.05)
    if fim - ini < 0.3: continue
    txt = [w["p"].strip(",.!") if k == len(b) - 1 else w["p"].rstrip(",") for k, w in enumerate(b)]
    txt = [t.rstrip(",") for t in txt]
    chave = next((k for k, w in enumerate(b) if w["p"].lower().strip(".,?!") in CHAVES), None)
    out.append({"id": f"l{len(out)+1:03d}", "ini": round(ini, 3), "fim": round(fim, 3), "palavras": txt, "chave": chave, "quem": b[0]["quem"]})
json.dump(out, open(f"{C}/legendas_{K}_v02.json", "w"), ensure_ascii=False, indent=0)
print(K, len(out), "blocos;", " | ".join(" ".join(o["palavras"]) for o in out[:12]))
