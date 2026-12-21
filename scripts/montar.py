#!/usr/bin/env python3
"""Montagem final (Caminho C): cortes + fundo novo (recorte) + câmara + animações + legendas + som -> MP4.
Uso: montar.py <pasta> <h|v> <saida.mp4> [--rascunho] [--ate SEG]
Tudo em tempo de saída; os ficheiros de cada etapa estão em _CLAUDE/."""
import sys, json, subprocess, os, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P, K, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
RASC = "--rascunho" in sys.argv
ATE = float(sys.argv[sys.argv.index("--ate") + 1]) if "--ate" in sys.argv else None
C = f"{P}/_CLAUDE"; FPS = 30; SW, SH = 1920, 1080
OW, OH = (1920, 1080) if K == "h" else (1080, 1920)
edl = json.load(open(f"{C}/cortes_v01.json"))[K]
cam = json.load(open(f"{C}/camara_v01.json"))[K]
jobs = json.load(open(f"{C}/animacoes/jobs_{K}.json"))
plano = {a["id"]: a for a in json.load(open(f"{C}/animacoes_plano_v01.json"))["animacoes"]}
legs = json.load(open(f"{C}/legendas_{K}_v01.json"))
ro = json.load(open(f"{C}/rostos.json"))
mix = f"{C}/som/mix_{K}_v01.wav"
dur_total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mix], capture_output=True, text=True).stdout)
if ATE: dur_total = min(dur_total, ATE)
N = int(round(dur_total * FPS))

# ---------- fundo Skalla ----------
def fundo(w, h, leds):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    bg = np.zeros((h, w, 3), np.float32) + np.array([11, 10, 16], np.float32) / 255
    def glow(cx, cy, r, c, a): return np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r)))[..., None] * np.array(c, np.float32) / 255 * a
    bg += glow(w * .5, h * .36, w * .27 if w > h else w * .55, (139, 92, 246), .30)
    bg += glow(w * .12, h * .18, w * .2, (91, 60, 200), .16) + glow(w * .9, h * .22, w * .2, (91, 60, 200), .16)
    for cx in leds:
        tubo = np.exp(-((x - cx) ** 2) / (2 * 7 ** 2)) * ((y > h * .06) & (y < h * .7))
        halo = np.exp(-((x - cx) ** 2) / (2 * 70 ** 2)) * ((y > h * .03) & (y < h * .74)) * .22
        bg += tubo[..., None] * np.array([215, 200, 255], np.float32) / 255 * .75 + halo[..., None] * np.array([139, 92, 246], np.float32) / 255
    return np.clip(bg, 0, 1)
BG = fundo(SW, SH, (175, 1745))
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
MESA = np.clip((yy - (799 + 10 * xx / SW) + 3) / 6, 0, 1)[..., None]   # a mesa branca fica do vídeo original
BGV = fundo(1080, 1920, ()) if K == "v" else None

# ---------- leitura dos fotogramas cortados (vídeo e alfa, em sincronia) ----------
def leitor(src, pix, extra_vf=""):
    parts = []
    for i, c in enumerate(edl):
        a, b = int(round(c["inicio"] * FPS)), int(round(c["fim"] * FPS))
        parts.append(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[s{i}];")
    f = "".join(parts) + "".join(f"[s{i}]" for i in range(len(edl))) + f"concat=n={len(edl)}:v=1:a=0,format={pix}[o]"
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-filter_complex", f, "-map", "[o]", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
pv = leitor(f"{P}/skallavideo.MOV", "rgb24"); pa = leitor(f"{C}/alfa_v01.mkv", "gray")
FB, AB = SW * SH * 3, SW * SH

# ---------- câmara ----------
def plano_cam(t):
    for p in cam:
        if p["ini"] - 1e-6 <= t < p["fim"]: return p
    return cam[-1]
def transf(p):
    """devolve (x0, y0, cw, ch, escala) do recorte na imagem de origem"""
    if K == "h":
        z = p["zoom"]; cw, ch = SW / z, SH / z; return (SW - cw) / 2, 0.0, cw, ch, z
    if p.get("tipo") == "aberto": return None
    z = p["zoom"]; ch = SH / z; cw = ch * 9 / 16
    x0 = min(max(p["cx"] - cw / 2, 0), SW - cw); return x0, 0.0, cw, ch, OH / ch

# ---------- legendas ----------
FONTE = f"/home/user/skalla-edicao/motion/fonts/Outfit.ttf"
FS = 52 if K == "h" else 78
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
    out = Image.alpha_composite(sh, txt)
    return np.asarray(out).astype(np.float32) / 255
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
def pos_legenda(l, img):
    if l["id"] in POS: return POS[l["id"]]
    t = l["ini"] + 0.05; p = plano_cam(t); tr = transf(p); h, w = img.shape[:2]
    quem = l["quem"] if l["quem"] in ro else None
    if quem:
        cx, cy, fw = cara(quem, origem(t)); qx, qy = cx, cy + 0.62 * fw
    else: qx, qy = SW / 2, 420
    if tr is None:  # vertical aberto
        X, Y = OW / 2, 1300
    else:
        x0, y0, cw, ch, s = tr; X, Y = (qx - x0) * s, (qy - y0) * s + (18 if K == "h" else 40)
    if K == "h":
        if any(a - .2 <= t <= b + .2 for a, b in SOBRE):   # não pisar a coluna das animações
            if quem == "Pedro": X = min(X, 750 - w / 2)
            elif quem == "Mariana": X = max(X, 1130 + w / 2)
        X = min(max(X, 40 + w / 2), OW - 40 - w / 2)
    else:
        X = min(max(X, 60 + w / 2), OW - 170 - w / 2); Y = min(max(Y, OH * .14), OH * .48)
    POS[l["id"]] = (int(X - w / 2), int(Y)); return POS[l["id"]]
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
enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-i", mix, "-t", f"{N / FPS:.3f}",
       "-map", "0:v", "-map", "1:a", "-c:v", "libx264"]
enc += (["-preset", "veryfast", "-crf", "26", "-vf", "scale=iw/2:-2"] if RASC else ["-preset", "slow", "-crf", "18", "-profile:v", "high"])
enc += ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT]
pe = subprocess.Popen(enc, stdin=subprocess.PIPE)

ultimo = None
for n in range(N):
    t = n / FPS
    bv = pv.stdout.read(FB); ba = pa.stdout.read(AB)
    if len(bv) == FB and len(ba) == AB:
        im = np.frombuffer(bv, np.uint8).reshape(SH, SW, 3).astype(np.float32) / 255
        al = np.frombuffer(ba, np.uint8).reshape(SH, SW, 1).astype(np.float32) / 255
        # despill verde nas bordas (reflexo da parede)
        borda = (al < .995) & (al > .005)
        g = im[..., 1:2]; lim = (im[..., 0:1] + im[..., 2:3]) / 2 + .06
        im[..., 1:2] = np.where(borda, np.minimum(g, lim), g)
        A = np.maximum(al, MESA)
        ultimo = im * A + BG * (1 - A)
    fr0 = ultimo
    p = plano_cam(t); tr = transf(p)
    if tr is None:
        fr = BGV.copy(); pequeno = cv2.resize(fr0, (1080, 608), interpolation=cv2.INTER_AREA); fr[560:1168] = pequeno
    else:
        x0, y0, cw, ch, s = tr
        crop = fr0[int(round(y0)):int(round(y0 + ch)), int(round(x0)):int(round(x0 + cw))]
        fr = cv2.resize(crop, (OW, OH), interpolation=cv2.INTER_CUBIC)
    # animações
    for j in jobs:
        f = int(round((t - j["inicio_saida"]) * FPS))
        if 0 <= f < round(j["dur"] * FPS):
            png = os.path.join(j["out"], f"f{f:05d}.png")
            if os.path.exists(png):
                o = cv2.imread(png, cv2.IMREAD_UNCHANGED)
                if o is not None:
                    if o.ndim == 2: o = cv2.cvtColor(o, cv2.COLOR_GRAY2BGR)
                    if o.shape[2] == 3: o = np.dstack([o, np.full(o.shape[:2], 255, o.dtype)])  # ecrã inteiro: PNG sem alfa
                    o = o[..., [2, 1, 0, 3]].astype(np.float32) / 255; cola(fr, o, 0, 0)
    # legendas (entrada rápida em 4 fotogramas, sem fade de saída)
    for l, img in LEG:
        if l["ini"] <= t < l["fim"]:
            x, y = pos_legenda(l, img); k = min(1, (t - l["ini"]) * FPS / 4); e = 1 - (1 - k) ** 3
            cola(fr, img, x, y, alpha=e, escala=.88 + .12 * e)
    pe.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
    if n % 300 == 0: print(K, n, "/", N, flush=True)
pe.stdin.close(); pe.wait(); pv.kill(); pa.kill()
print("ok", OUT, N, "fotogramas")
