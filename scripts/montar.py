#!/usr/bin/env python3
"""Montagem final v02: cortes + fundo novo (recorte) + câmara dinâmica + animações + legendas + transições + som -> MP4.
Uso: montar.py <pasta> <h|v> <saida.mp4> [--rascunho] [--de SEG] [--ate SEG]
- Palco: a imagem de origem fica dentro de um fundo sintético maior (PADX dos lados, PADY em cima), para a câmara
  poder deixar folga por cima das cabeças. Onde o cabelo toca no topo da gravação, é reconstruído (espelho, em cúpula).
- Bordas sem auréola: composição com a placa limpa da parede -> out = im + (1-a)*(fundo_novo - parede).
- Transições entre takes: slide com swipe (8 fotogramas, desfoque de movimento), direção = camara_v02 'dirs'.
Tudo em tempo de saída; os ficheiros de cada etapa estão em _CLAUDE/."""
import comum
import os, sys, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P, K, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
RASC = "--rascunho" in sys.argv
SEM_LEDS = "--sem-leds" in sys.argv      # cenário sem os tubos de luz laterais
LIMPO = "--limpo" in sys.argv
ANTIGO = "--leds" in sys.argv            # cenário antigo, com os tubos de luz laterais
CHAO = not (ANTIGO or SEM_LEDS or "--profundo" in sys.argv)   # PADRÃO: luz a subir do chão atrás da mesa: azul à esquerda, roxa à direita
PROF = "--profundo" in sys.argv          # cenário com profundidade: fundo desfocado (bokeh), paralaxe, sombra e luz de contorno            # só o cenário: plano aberto fixo, sem animações nem legendas
ATE = float(sys.argv[sys.argv.index("--ate") + 1]) if "--ate" in sys.argv else None
DE = float(sys.argv[sys.argv.index("--de") + 1]) if "--de" in sys.argv else 0.0
C = f"{P}/_CLAUDE"; FPS = 30; SW, SH = 1920, 1080
OW, OH = (1920, 1080) if K == "h" else (1080, 1920)
edl = json.load(open(f"{C}/cortes_atual.json"))[K]
CAM = json.load(open(f"{C}/camara_v02.json"))[K]; cam = CAM["planos"]; JUN = CAM["juncoes"]; DIRS = CAM["dirs"]
PADX, PADY = CAM["pad"]; CAP = CAM["cap"]; STW, STH = SW + 2 * PADX, SH + PADY
jobs = json.load(open(f"{C}/animacoes/jobs_{K}.json"))
plano = {a["id"]: a for a in json.load(open(f"{C}/animacoes_plano_v01.json"))["animacoes"]}
legs = json.load(open(f"{C}/legendas_{K}_v02.json"))
ro = json.load(open(f"{C}/rostos.json"))
mix = f"{C}/som/mix_{K}_v02.wav"
dur_total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mix], capture_output=True, text=True).stdout)
if ATE: dur_total = min(dur_total, ATE)
N0, N = int(round(DE * FPS)), int(round(dur_total * FPS))

# ---------- fundo Skalla (coordenadas da origem; ox/oy = onde fica a origem dentro da tela) ----------
def fundo(w, h, ox, oy, leds):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x -= ox; y -= oy
    bg = np.zeros((h, w, 3), np.float32) + np.array([11, 10, 16], np.float32) / 255
    def glow(cx, cy, r, c, a): return np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r)))[..., None] * np.array(c, np.float32) / 255 * a
    bg += glow(SW * .5, SH * .36, SW * .27, (139, 92, 246), .30)
    bg += glow(SW * .12, SH * .18, SW * .2, (91, 60, 200), .16) + glow(SW * .9, SH * .22, SW * .2, (91, 60, 200), .16)
    for cx in leds:
        tubo = np.exp(-((x - cx) ** 2) / (2 * 7 ** 2)) * ((y > -PADY - 10) & (y < SH * .7))
        halo = np.exp(-((x - cx) ** 2) / (2 * 70 ** 2)) * ((y > -PADY - 10) & (y < SH * .74)) * .22
        bg += tubo[..., None] * np.array([215, 200, 255], np.float32) / 255 * .75 + halo[..., None] * np.array([139, 92, 246], np.float32) / 255
    return np.clip(bg, 0, 1)
BGS = fundo(STW, STH, PADX, PADY, () if SEM_LEDS else (175, 1745))
def cenario_profundo(w, h):
    """estúdio fora de foco: brilho roxo, luzes ao longe desfocadas (bokeh), névoa junto à mesa"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x -= PADX; y -= PADY
    bg = np.zeros((h, w, 3), np.float32) + (np.array([13, 10, 24]) + (y / SH).clip(0, 1)[..., None] * np.array([6, 4, 12])) / 255
    def glow(cx, cy, r, c, a): return np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r)))[..., None] * np.array(c, np.float32) / 255 * a
    bg += glow(SW * .5, SH * .42, SW * .33, (139, 92, 246), .26) + glow(SW * .08, SH * .1, SW * .25, (91, 60, 200), .18) + glow(SW * .95, SH * .15, SW * .25, (91, 60, 200), .18)
    rng = np.random.default_rng(7); bok = np.zeros_like(bg)
    cores = [(139, 92, 246)] * 5 + [(196, 181, 253)] * 3 + [(255, 214, 170)] * 1
    for _ in range(38):
        cx, cy = rng.uniform(-PADX, SW + PADX), rng.uniform(SH * .05, SH * .6); r = rng.uniform(10, 38)
        c = np.array(cores[rng.integers(len(cores))], np.float32) / 255 * rng.uniform(.07, .2)
        disc = np.zeros((h, w), np.float32); cv2.circle(disc, (int(cx + PADX), int(cy + PADY)), int(r), 1.0, -1, cv2.LINE_AA)
        bok += disc[..., None] * c
    bok = cv2.GaussianBlur(bok, (0, 0), 6); bg = 1 - (1 - bg) * (1 - bok)
    bg += glow(SW * .5, SH * .8, SW * .6, (120, 90, 200), .10)                     # névoa junto à mesa
    return np.clip(cv2.GaussianBlur(bg, (0, 0), 2), 0, 1)
def cenario_luz_chao(w, h):
    """parede escura banhada por duas luzes pousadas no chão (escondidas pela mesa), a abrir e a perder força para cima"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x -= PADX; y -= PADY
    bg = np.zeros((h, w, 3), np.float32) + np.array([13, 11, 25], np.float32) / 255
    def sobe(cx, cor, forca, larg, abre, alt, yb=930):
        d = np.clip(yb - y, 0, None); lg = larg + abre * d
        return (np.exp(-((x - cx) ** 2) / (2 * lg ** 2)) * np.exp(-d / alt))[..., None] * np.array(cor, np.float32) / 255 * forca
    AZ, RX = (48, 92, 255), (158, 66, 246)
    e, d = (RX, AZ) if comum.plano_cfg(P).get("luz_trocada") else (AZ, RX)         # cor contrastante com a roupa de cada um
    bg += sobe(200, e, 2.1, 190, .36, 330) + sobe(1720, d, 2.1, 190, .36, 330)
    bg += sobe(960, (104, 80, 250), 1.0, 300, .22, 330)                           # os dois tons misturam-se ao centro
    bg = 1 - np.exp(-1.35 * bg)                                                    # sem zonas queimadas
    bg += np.random.default_rng(3).normal(0, 1.1 / 255, (h, w, 1)).astype(np.float32)   # grão leve: evita faixas no degradê
    return np.clip(bg, 0, 1).astype(np.float32)
if PROF: BGS = cenario_profundo(STW, STH)
if CHAO: BGS = cenario_luz_chao(STW, STH)
BGsrc = BGS[PADY:, PADX:PADX + SW]
VIG = None
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
CFG = comum.plano_cfg(P)
LM = CFG.get("mesa", [[0, 799], [SW, 809]])                       # linha de trás da mesa: pontos (x, y) na gravação
MESA = np.clip((yy - np.interp(xx, [q[0] for q in LM], [q[1] for q in LM]) + 3) / 6, 0, 1)[..., None]   # a mesa branca fica do vídeo original
BGV = fundo(1080, 1920, 0, 0, ()) if K == "v" else None

# ---------- placa limpa da parede (mediana dos píxeis sem pessoa), em cache ----------
pl_path = f"{C}/placa_parede.npy"
if not os.path.exists(pl_path):
    hw, hh = SW // 2, SH // 2
    def ler(src, pix, ch):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps=0.5,scale={hw}:{hh}", "-f", "rawvideo", "-pix_fmt", pix, "-"], capture_output=True).stdout
        return np.frombuffer(r, np.uint8).reshape(-1, hh, hw, ch)
    V = ler(comum.video(P), "rgb24", 3); A = ler(comum.alfa(P), "gray", 1)[..., 0]; n = min(len(V), len(A))
    livre = np.stack([cv2.dilate(A[i], np.ones((25, 25), np.uint8)) < 6 for i in range(n)])
    Vf = np.where(livre[..., None], V[:n].astype(np.float32), np.nan)
    med = np.nanmedian(Vf, axis=0); buraco = np.isnan(med[..., 0])
    med = np.nan_to_num(med).astype(np.uint8); med = cv2.inpaint(med, buraco.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
    med = cv2.GaussianBlur(med, (0, 0), 2)
    np.save(pl_path, cv2.resize(med, (SW, SH), interpolation=cv2.INTER_CUBIC))
PLACA = np.load(pl_path).astype(np.float32) / 255
DIF = BGsrc - PLACA          # o que é preciso somar onde a pessoa é semitransparente

# ---------- leitura dos fotogramas cortados (vídeo e alfa, em sincronia) ----------
def leitor(src, pix):
    """um só fluxo com select (o trim+concat guardava imagens na memória até rebentar)"""
    sel = "+".join(f"between(n,{int(round(c['inicio'] * FPS))},{int(round(c['fim'] * FPS)) - 1})" for c in edl)
    f = f"select='{sel}',setpts=N/{FPS}/TB,format={pix}"
    if N0: f += f",trim=start_frame={N0},setpts=PTS-STARTPTS"
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f, "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
pv = leitor(comum.video(P), "rgb24"); pa = leitor(comum.alfa(P), "gray")
FB, AB = SW * SH * 3, SW * SH

# ---------- luz e cor da gravação ----------
CLARO = float(os.environ.get("CLARO", .75))     # 0 = como foi gravado; .75 = padrão; 1 = forte
_g = 1 + (np.array([.955, 1.035, 1.20], np.float32) - 1) * min(CLARO * 1.34, 1)      # tira o amarelo da luz da sala
def clarear(im):
    """corrige o amarelo e levanta sobretudo os tons médios (pele); pretos ficam pretos, altas luzes não queimam.
    Só depende do brilho de cada ponto (nunca da zona do ecrã), senão aparece uma linha nas mangas junto à mesa."""
    im = np.clip(im * _g, 0, None)
    y = (im @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    ganho = np.clip(y, 1e-3, 1) ** (-.36 * CLARO)
    p = np.clip((y - .03) / .27, 0, 1); p = p * p * (3 - 2 * p)         # quanto do ganho entra: pouco nos pretos
    o = im * (1 + (np.minimum(ganho, 1.6) - 1) * (.35 + .65 * p))
    k = .80
    def ombro(v): return np.where(v > k, k + (1 - k) * (1 - np.exp(-(v - k) / (1 - k))), v)
    m = o.max(2, keepdims=True)
    return np.clip(.45 * o * ombro(m) / np.maximum(m, 1e-4) + .55 * ombro(o), 0, 1).astype(np.float32)

def compor(im, al):
    """palco (STH x STW): fundo novo + pessoa sem auréola + topo do cabelo reconstruído"""
    al2 = al[..., 0]
    a = np.clip((cv2.GaussianBlur(al2, (0, 0), 1.0) - .22) / .7, 0, 1)[..., None] ** 1.15   # borda suave, sem o brilho de fora
    im = clarear(im)
    # cor das bordas = cor da pessoa mais próxima (tira a parede sem endurecer o contorno)
    core = (al2 > .97).astype(np.float32)
    num = cv2.GaussianBlur(im * core[..., None], (0, 0), 5); den = cv2.GaussianBlur(core, (0, 0), 5)[..., None]
    F = np.where(den > .02, num / np.maximum(den, 1e-3), im)
    w = np.clip((a - .85) / .12, 0, 1); fg = im * w + F * (1 - w)
    fg[..., 1:2] = np.minimum(fg[..., 1:2], np.maximum(fg[..., 0:1], fg[..., 2:3]))     # nada de verde da parede
    fg = fg * (1 - MESA) + im * MESA
    A = np.maximum(a, MESA)
    out = fg * A + BGsrc * (1 - A)
    ST = BGS.copy(); ST[PADY:, PADX:PADX + SW] = np.clip(out, 0, 1)
    if PROF:                                     # camadas separadas para a paralaxe
        global PF, PA
        PF = np.zeros((STH, STW, 3), np.float32); PA = np.zeros((STH, STW, 1), np.float32)
        PF[PADY:, PADX:PADX + SW] = np.clip(fg, 0, 1) * A; PA[PADY:, PADX:PADX + SW] = A
    return ST

# ---------- câmara ----------
def ease(p): return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def idx_plano(t):
    for i, p in enumerate(cam):
        if p["ini"] - 1e-6 <= t < p["fim"]: return i
    return len(cam) - 1
DESL = 0.5 if K == "h" else 0.4
def camara(t):
    """(x0, y0, cw, ch, anim_dx, tipo) com passagem deslizada"""
    i = idx_plano(t); p = cam[i]; v = np.array([p["x0"], p["y0"], p["cw"], p["ch"], p.get("anim_dx", 0)], np.float64)
    if p["trans"] == "desliza" and i > 0 and t < p["ini"] + DESL:
        q = cam[i - 1]
        if not (K == "v" and "aberto" in (p["tipo"], q["tipo"])):
            u = np.array([q["x0"], q["y0"], q["cw"], q["ch"], q.get("anim_dx", 0)], np.float64); y0max = max(u[1], v[1]); v = u + (v - u) * ease((t - p["ini"]) / DESL)
            if y0max >= 0: v[1] = max(v[1], 0.0)      # na passagem nunca se mostra acima do topo da gravação
    return v, p["tipo"]

# ---------- legendas ----------
FONTE = f"/home/user/skalla-edicao/motion/fonts/Outfit.ttf"
FS = 52 if K == "h" else 74
def fonte():
    f = ImageFont.truetype(FONTE, FS)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f
F = fonte(); ESP = F.getlength(" ")
def imagem_legenda(l):
    ws = l["palavras"]; larg = [F.getlength(w) for w in ws]; tw = int(sum(larg) + ESP * (len(ws) - 1)) + 40
    th = int(FS * 1.5) + 30
    txt = Image.new("RGBA", (tw, th)); d = ImageDraw.Draw(txt); x = 20
    for i, w in enumerate(ws):
        d.text((x, 12), w, font=F, fill=(196, 181, 253, 255) if i == l["chave"] else (255, 255, 255, 255), stroke_width=3 if K == "h" else 4, stroke_fill=(11, 10, 16, 150)); x += larg[i] + ESP
    a = np.asarray(txt)[..., 3]
    sombra = Image.fromarray(a).filter(ImageFilter.GaussianBlur(6)); sombra = Image.fromarray(np.minimum(255, np.asarray(sombra) * 1.1).astype(np.uint8))
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); sh.putalpha(sombra); sh = sh.transform(sh.size, Image.AFFINE, (1, 0, 0, 0, 1, -3))
    img = np.asarray(Image.alpha_composite(sh, txt)).astype(np.float32) / 255
    maxw = OW - (120 if K == "v" else 160)                     # nunca sai do ecrã: encolhe se for preciso
    if img.shape[1] > maxw: img = cv2.resize(img, (maxw, int(img.shape[0] * maxw / img.shape[1])), interpolation=cv2.INTER_AREA)
    return img
LEG = [(l, imagem_legenda(l)) for l in legs]
SOBRE = [(j["inicio_saida"], j["inicio_saida"] + j["dur"]) for j in jobs if not j.get("zona") and plano[j["id"]]["tipo"] == "sobreposicao"]
def origem(t):
    acc = 0
    for c in edl:
        d = c["fim"] - c["inicio"]
        if t <= acc + d: return c["inicio"] + t - acc
        acc += d
    return edl[-1]["fim"]
def cara(nome, to):
    r = ro[nome]; i = min(int(to / r["dt"]), len(r["cx"]) - 1); return r["cx"][i], r["cy"][i], r["w"][i]
POS = {}
def pos_legenda(l, img, tq):
    """segue a câmara do momento (a pessoa fica no sítio da origem no início da legenda)"""
    t = l["ini"] + 0.05; (x0, y0, cw, ch, dx), tipo = camara(tq); h, w = img.shape[:2]
    if K == "v":                                                # faixa fixa em baixo (~76% da altura)
        return (int(OW / 2 - w / 2), int(OH * .755 - h / 2))
    s = OW / cw; quem = l["quem"] if l["quem"] in ro else None
    if quem:
        cx, cy, fw = cara(quem, origem(t)); X, Y = (cx - x0) * s, (cy - y0 + 1.18 * fw) * s   # à altura do peito
    else: X, Y = OW / 2, OH * .62
    if any(a - .2 <= tq <= b + .2 for a, b in SOBRE):           # não pisar a coluna da animação do meio
        cl, cr = 765 + dx - 15, 1115 + dx + 15
        if X + w / 2 > cl and X - w / 2 < cr: X = min(X, cl - w / 2) if X < (cl + cr) / 2 else max(X, cr + w / 2)
    X = min(max(X, 40 + w / 2), OW - 40 - w / 2); Y = min(max(Y, OH * .45), OH - 60 - h)
    return (int(X - w / 2), int(Y))
def cola(fr, img, x, y, alpha=1.0, escala=1.0):
    if escala != 1.0:
        h, w = img.shape[:2]; nw, nh = max(1, int(w * escala)), max(1, int(h * escala))
        img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR); x += (w - nw) // 2; y += (h - nh) // 2
    h, w = img.shape[:2]; x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, fr.shape[1]), min(y + h, fr.shape[0])
    if x1 <= x0 or y1 <= y0: return
    sub = img[y0 - y:y1 - y, x0 - x:x1 - x]; a = sub[..., 3:4] * alpha
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - a) + sub[..., :3] * a

# ---------- codificação ----------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-ss", f"{N0 / FPS:.3f}", "-i", mix, "-t", f"{(N - N0) / FPS:.3f}",
       "-map", "0:v", "-map", "1:a", "-c:v", "libx264"]
enc += (["-preset", "veryfast", "-crf", "26", "-vf", "scale=iw/2:-2"] if RASC else ["-preset", "slow", "-crf", "18", "-profile:v", "high"])
enc += ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
pe = subprocess.Popen(enc, stdin=subprocess.PIPE)

TD = 7                                                          # fotogramas da transição entre takes
ST = None; anterior = None; congelado = {}
for n in range(N0, N):
    t = n / FPS
    bv = pv.stdout.read(FB); ba = pa.stdout.read(AB)
    if len(bv) == FB and len(ba) == AB:
        im = np.frombuffer(bv, np.uint8).reshape(SH, SW, 3).astype(np.float32) / 255
        al = np.frombuffer(ba, np.uint8).reshape(SH, SW, 1).astype(np.float32) / 255
        ST = compor(im, al)
    elif n < N - 3:
        sys.exit(f"ERRO: a leitura da gravação parou no fotograma {n} (falta de memória?) — não entregar este vídeo")
    (x0, y0, cw, ch, dx), tipo = camara(t)
    if LIMPO: x0, y0, cw, ch, dx, tipo = 0.0, 0.0, float(SW), float(SH), 0, "aberto_h"
    if LIMPO and PROF:                           # aproximação lenta para se ver a paralaxe
        e = ease((t - DE) / max(.1, (N - N0) / FPS)); z = 1 + .09 * e; cw, ch = SW / z, SH / z; x0 = (SW - cw) / 2 + 40 * e; y0 = 0.0
    if tipo == "aberto" and K == "v":
        fr = BGV.copy(); fr[560:1168] = cv2.resize(ST[PADY:, PADX:PADX + SW], (1080, 608), interpolation=cv2.INTER_AREA)
    else:
        s = OW / cw; M = np.array([[s, 0, -(x0 + PADX) * s], [0, s, -(y0 + PADY) * s]], np.float32)
        if not PROF: fr = cv2.warpAffine(ST, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        else:
            # fundo mexe-se 40% do que a câmara mexe (está "longe"); pessoas mexem-se 100%
            z = SW / cw; zb = 1 + (z - 1) * .4; cwb, chb = SW / zb, SH / zb
            c0x, c0y = PADX + SW / 2, PADY + SH / 2; cx, cy = x0 + PADX + cw / 2, y0 + PADY + ch / 2
            bx, by = c0x + (cx - c0x) * .4 - cwb / 2, c0y + (cy - c0y) * .4 - chb / 2; sb = OW / cwb
            Mb = np.array([[sb, 0, -bx * sb], [0, sb, -by * sb]], np.float32)
            bgw = cv2.warpAffine(BGS, Mb, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            pw = cv2.warpAffine(PF, M, (OW, OH), flags=cv2.INTER_CUBIC); aw = cv2.warpAffine(PA, M, (OW, OH), flags=cv2.INTER_CUBIC)[..., None].clip(0, 1)
            som = cv2.GaussianBlur(np.roll(aw[..., 0], (16, 22), (0, 1)), (0, 0), 26)[..., None]      # sombra suave no fundo
            bgw = bgw * (1 - .5 * som)
            rim = np.clip(aw - cv2.GaussianBlur(aw, (0, 0), 4)[..., None], 0, 1)
            rim[int(OH * .7):] = 0                                                               # luz de contorno só em cima
            fr = pw + bgw * (1 - aw) + cv2.GaussianBlur(rim, (0, 0), 1.5)[..., None] * np.array([200, 180, 255], np.float32) / 255 * .22
            if VIG is None:
                yv, xv = np.mgrid[0:OH, 0:OW].astype(np.float32); VIG = (1 - .28 * (((xv / OW - .5) * 1.6) ** 2 + ((yv / OH - .5) * 1.4) ** 2)).clip(.6, 1)[..., None]
            fr = np.clip(fr, 0, 1) * VIG
    # animações (as do meio mudam de lado no grande plano)
    for j in ([] if LIMPO else jobs):
        f = int(round((t - j["inicio_saida"]) * FPS))
        if 0 <= f < round(j["dur"] * FPS):
            png = os.path.join(j["out"], f"f{f:05d}.png")
            if os.path.exists(png):
                o = cv2.imread(png, cv2.IMREAD_UNCHANGED)
                if o is not None:
                    if o.ndim == 2: o = cv2.cvtColor(o, cv2.COLOR_GRAY2BGR)
                    if o.shape[2] == 3: o = np.dstack([o, np.full(o.shape[:2], 255, o.dtype)])
                    o = o[..., [2, 1, 0, 3]].astype(np.float32) / 255
                    if j.get("zona"):               # ao lado de quem fala, por trás das pessoas (as mãos passam à frente)
                        pess = np.zeros((STH, STW), np.float32); pess[PADY:, PADX:PADX + SW] = np.maximum(np.clip((cv2.GaussianBlur(al[..., 0], (0, 0), 1) - .35) / .5, 0, 1), MESA[..., 0])
                        pw = cv2.warpAffine(pess, M, (OW, OH), flags=cv2.INTER_LINEAR)[..., None]; com = fr.copy(); cola(com, o, 0, 0)
                        fr = fr * pw + com * (1 - pw); continue
                    cola(fr, o, int(round(dx)) if (K == "h" and plano[j["id"]]["tipo"] == "sobreposicao") else 0, 0)
    for l, img in ([] if LIMPO else LEG):
        if l["ini"] <= t < l["fim"]:
            x, y = pos_legenda(l, img, t); k = min(1, (t - l["ini"]) * FPS / 4); e = 1 - (1 - k) ** 3
            cola(fr, img, x, y, alpha=e, escala=.88 + .12 * e)
    # transição entre takes: o fotograma que sai desliza para fora, o novo entra atrás (com desfoque de movimento)
    for tj, dr in ([] if LIMPO else zip(JUN, DIRS)):
        nj = int(round(tj * FPS))
        if nj <= n < nj + TD:
            if nj not in congelado: congelado[nj] = anterior if anterior is not None else fr.copy()
            k = (n - nj + 1) / (TD + 1); p = ease(k); v = ease(min(1, k + .5 / TD)) - ease(max(0, k - .5 / TD))
            off = int(round(p * OW)); sai = congelado[nj]; novo = fr
            comb = np.empty_like(fr)
            if dr > 0: comb[:, :OW - off] = sai[:, off:]; comb[:, OW - off:] = novo[:, :off]
            else: comb[:, off:] = sai[:, :OW - off]; comb[:, :off] = novo[:, OW - off:]
            kb = int(min(70, max(1, v * OW * .22)))
            fr = cv2.blur(comb, (kb, 1)) if kb > 2 else comb
    anterior = fr
    pe.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
    if n % 300 == 0: print(K, n, "/", N, flush=True)
pe.stdin.close(); pe.wait(); pv.kill(); pa.kill()
print("ok", OUT, N - N0, "fotogramas")
