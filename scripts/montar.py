#!/usr/bin/env python3
"""Montagem final v02: cortes + fundo novo (recorte) + câmara dinâmica + animações + legendas + transições + som -> MP4.
Uso: montar.py <pasta> <h|v> <saida.mp4> [--rascunho] [--de SEG] [--ate SEG]
- Palco: a imagem de origem fica dentro de um fundo sintético maior (PADX dos lados, PADY em cima), para a câmara
  poder deixar folga por cima das cabeças. Onde o cabelo toca no topo da gravação, é reconstruído (espelho, em cúpula).
- Bordas sem auréola: composição com a placa limpa da parede -> out = im + (1-a)*(fundo_novo - parede).
- Transições entre takes: slide com swipe (8 fotogramas, desfoque de movimento), direção = camara_v02 'dirs'.
Tudo em tempo de saída; os ficheiros de cada etapa estão em _CLAUDE/."""
import sys, json, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P, K, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
RASC = "--rascunho" in sys.argv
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
BGS = fundo(STW, STH, PADX, PADY, (175, 1745))
BGsrc = BGS[PADY:, PADX:PADX + SW]
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
MESA = np.clip((yy - (799 + 10 * xx / SW) + 3) / 6, 0, 1)[..., None]   # a mesa branca fica do vídeo original
BGV = fundo(1080, 1920, 0, 0, ()) if K == "v" else None

# ---------- placa limpa da parede (mediana dos píxeis sem pessoa), em cache ----------
pl_path = f"{C}/placa_parede.npy"
if not os.path.exists(pl_path):
    hw, hh = SW // 2, SH // 2
    def ler(src, pix, ch):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps=0.5,scale={hw}:{hh}", "-f", "rawvideo", "-pix_fmt", pix, "-"], capture_output=True).stdout
        return np.frombuffer(r, np.uint8).reshape(-1, hh, hw, ch)
    V = ler(f"{P}/skallavideo.MOV", "rgb24", 3); A = ler(f"{C}/alfa_v01.mkv", "gray", 1)[..., 0]; n = min(len(V), len(A))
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
    parts = []
    for i, c in enumerate(edl):
        a, b = int(round(c["inicio"] * FPS)), int(round(c["fim"] * FPS))
        parts.append(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[s{i}];")
    f = "".join(parts) + "".join(f"[s{i}]" for i in range(len(edl))) + f"concat=n={len(edl)}:v=1:a=0,format={pix}[o]"
    if N0: f += f";[o]trim=start_frame={N0},setpts=PTS-STARTPTS[o2]"
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-filter_complex", f, "-map", "[o2]" if N0 else "[o]", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
pv = leitor(f"{P}/skallavideo.MOV", "rgb24"); pa = leitor(f"{C}/alfa_v01.mkv", "gray")
FB, AB = SW * SH * 3, SW * SH

def compor(im, al):
    """palco (STH x STW): fundo novo + pessoa sem auréola + topo do cabelo reconstruído"""
    a = np.clip((cv2.erode(al, np.ones((3, 3), np.uint8))[..., None] - 0.05) / 0.95, 0, 1)   # aperta ~1-2 px a borda (tira a risca clara)
    A = np.maximum(a, MESA)
    im = np.clip((im - 0.5) * 1.04 + 0.49, 0, 1)                # um pouco mais de contraste na pessoa
    out = im + (1 - A) * DIF                                    # tira a cor da parede das bordas
    borda = (A > .01) & (A < .99)
    g = out[..., 1:2]; lim = np.maximum(out[..., 0:1], out[..., 2:3]) + .02
    out[..., 1:2] = np.where(borda, np.minimum(g, lim), g)     # resto de verde nas pontas
    out[..., 1:2] = np.minimum(out[..., 1:2], np.maximum(out[..., 0:1], out[..., 2:3]) + .03)   # verde da parede (óculos, cabelo)
    out = np.where(A > .01, out, BGsrc)
    ST = BGS.copy(); ST[PADY:, PADX:PADX + SW] = np.clip(out, 0, 1)
    # cabelo cortado pelo topo da gravação: em vez de um corte a direito, a ponta do cabelo esbate-se em cúpula
    r0 = (al[:4, :, 0].max(0) > .3).astype(np.uint8)[None, :]
    r0 = cv2.morphologyEx(r0, cv2.MORPH_CLOSE, np.ones((1, 41), np.uint8))[0].astype(np.int8); d = np.diff(np.concatenate([[0], r0, [0]]))
    for xa, xb in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
        w = xb - xa
        if w < 4: continue
        R = 26; xa2, xb2 = max(0, xa - 30), min(SW, xb + 30); cxr = (xa + xb) / 2
        rr = np.arange(R, dtype=np.float32)[:, None]; u = np.clip(np.abs(np.arange(xa2, xb2, dtype=np.float32)[None, :] - cxr) / (w / 2 + 30), 0, 1)
        f = np.clip((rr - 3 - 16 * u ** 2) / 10, 0, 1)[..., None]
        reg = ST[PADY:PADY + R, PADX + xa2:PADX + xb2]; reg[:] = reg * f + BGS[PADY:PADY + R, PADX + xa2:PADX + xb2] * (1 - f)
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
            u = np.array([q["x0"], q["y0"], q["cw"], q["ch"], q.get("anim_dx", 0)], np.float64); v = u + (v - u) * ease((t - p["ini"]) / DESL)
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
SOBRE = [(j["inicio_saida"], j["inicio_saida"] + j["dur"]) for j in jobs if plano[j["id"]]["tipo"] == "sobreposicao"]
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
    (x0, y0, cw, ch, dx), tipo = camara(t)
    if tipo == "aberto" and K == "v":
        fr = BGV.copy(); fr[560:1168] = cv2.resize(ST[PADY:, PADX:PADX + SW], (1080, 608), interpolation=cv2.INTER_AREA)
    else:
        s = OW / cw; M = np.array([[s, 0, -(x0 + PADX) * s], [0, s, -(y0 + PADY) * s]], np.float32)
        fr = cv2.warpAffine(ST, M, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # animações (as do meio mudam de lado no grande plano)
    for j in jobs:
        f = int(round((t - j["inicio_saida"]) * FPS))
        if 0 <= f < round(j["dur"] * FPS):
            png = os.path.join(j["out"], f"f{f:05d}.png")
            if os.path.exists(png):
                o = cv2.imread(png, cv2.IMREAD_UNCHANGED)
                if o is not None:
                    if o.ndim == 2: o = cv2.cvtColor(o, cv2.COLOR_GRAY2BGR)
                    if o.shape[2] == 3: o = np.dstack([o, np.full(o.shape[:2], 255, o.dtype)])
                    o = o[..., [2, 1, 0, 3]].astype(np.float32) / 255
                    cola(fr, o, int(round(dx)) if (K == "h" and plano[j["id"]]["tipo"] == "sobreposicao") else 0, 0)
    for l, img in LEG:
        if l["ini"] <= t < l["fim"]:
            x, y = pos_legenda(l, img, t); k = min(1, (t - l["ini"]) * FPS / 4); e = 1 - (1 - k) ** 3
            cola(fr, img, x, y, alpha=e, escala=.88 + .12 * e)
    # transição entre takes: o fotograma que sai desliza para fora, o novo entra atrás (com desfoque de movimento)
    for tj, dr in zip(JUN, DIRS):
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
