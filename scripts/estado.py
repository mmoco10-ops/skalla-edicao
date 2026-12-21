#!/usr/bin/env python3
"""Estado do vídeo (_CLAUDE/projeto.json) sem o ler inteiro.
Uso: estado.py <pasta> status | <bloco> [--json] | --item ID | --set caminho valor
     | --etapa nome=status | --pendencia etapa "texto" | --resolver ID | --init nome"""
import json, sys, os, datetime
ETAPAS = ["iniciar","preparar","cortes","animacoes_plano","materiais","animacoes","camara","som","legendas","entregar"]
STATUS = {"pendente","em_andamento","aguardando_aprovacao","aguardando_pedro","concluido","nao_precisa"}
def caminho(p): return os.path.join(p, "_CLAUDE", "projeto.json")
def ler(p):
    with open(caminho(p)) as f: return json.load(f)
def gravar(p, d):
    d["atualizado"] = datetime.datetime.now().isoformat(timespec="seconds")
    tmp = caminho(p) + ".tmp"
    with open(tmp, "w") as f: json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, caminho(p))
def resumo(v):
    if isinstance(v, dict): return {k: (f"<{len(x)} itens>" if isinstance(x,(list,dict)) else x) for k,x in v.items()}
    if isinstance(v, list): return f"{len(v)} itens: " + ", ".join(str(i.get('id','?')) if isinstance(i,dict) else str(i) for i in v[:30])
    return v
def achar(d, id_):
    def rec(x):
        if isinstance(x, dict):
            if x.get("id") == id_: return x
            for v in x.values():
                r = rec(v)
                if r: return r
        elif isinstance(x, list):
            for v in x:
                r = rec(v)
                if r: return r
    return rec(d)
def main(a):
    p, cmd = a[0], a[1]
    if cmd == "--init":
        os.makedirs(os.path.join(p, "_CLAUDE"), exist_ok=True)
        d = {"projeto": a[2], "perfil": "skalla", "etapas": {e: "pendente" for e in ETAPAS},
             "pendencias": [], "alertas": []}
        gravar(p, d); print("criado"); return
    d = ler(p)
    if cmd == "status":
        print("Projeto:", d.get("projeto"))
        for e in ETAPAS: print(f"  {e:16} {d['etapas'].get(e)}")
        pend = [x for x in d.get("pendencias", []) if not x.get("resolvida")]
        print("Pendências:", len(pend)); [print("  -", x["id"], x["etapa"], x["texto"]) for x in pend]
        print("Alertas:", len(d.get("alertas", []))); [print("  -", x) for x in d.get("alertas", [])]
        apr = os.path.join(p, "_CLAUDE", "aprendizados.md")
        n = sum(1 for l in open(apr) if l.startswith("- [ ]")) if os.path.exists(apr) else 0
        print("Aprendizados por aplicar:", n)
    elif cmd == "--item": print(json.dumps(achar(d, a[2]), ensure_ascii=False, indent=2))
    elif cmd == "--set":
        ks = a[2].split("."); x = d
        for k in ks[:-1]: x = x.setdefault(k, {})
        try: v = json.loads(a[3])
        except ValueError: v = a[3]
        x[ks[-1]] = v; gravar(p, d); print("ok")
    elif cmd == "--etapa":
        e, s = a[2].split("=")
        assert e in ETAPAS and s in STATUS, "etapa ou status inválido"
        d["etapas"][e] = s; gravar(p, d); print(e, "→", s)
    elif cmd == "--pendencia":
        n = len(d["pendencias"]) + 1
        d["pendencias"].append({"id": f"p{n:02d}", "etapa": a[2], "texto": a[3], "resolvida": False})
        gravar(p, d); print(f"p{n:02d}")
    elif cmd == "--resolver":
        for x in d["pendencias"]:
            if x["id"] == a[2]: x["resolvida"] = True
        gravar(p, d); print("ok")
    else:
        v = d.get(cmd)
        print(json.dumps(v if "--json" in a else resumo(v), ensure_ascii=False, indent=2))
if __name__ == "__main__": main(sys.argv[1:])
