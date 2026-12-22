#!/usr/bin/env python3
"""Som: voz cortada e tratada + efeitos sonoros sintetizados (sem música). Uso: som.py <pasta> <h|v>
Saída: _CLAUDE/som/mix_<k>_v02.wav (48 kHz estéreo) e _CLAUDE/som_v02_<k>.json (o quê, onde, nível)."""
import comum
import sys, json, subprocess, numpy as np, wave, os
P, K = sys.argv[1], sys.argv[2]; C = f"{P}/_CLAUDE"; SR = 48000; os.makedirs(f"{C}/som", exist_ok=True)
edl = json.load(open(f"{C}/cortes_atual.json"))[K]; jobs = {j["id"]: j for j in json.load(open(f"{C}/animacoes/jobs_{K}.json"))}
rng = np.random.default_rng(7)
def env(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def pop(f0=900, f1=420, d=.09):
    n = int(d * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / .02)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .03)
def tick(): n = int(.05 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 2400 * t) * .6 + rng.normal(0, .3, n)) * env(n, .0005, .008)
def click(): n = int(.06 * SR); return (rng.normal(0, 1, n) * env(n, .0003, .004) + np.sin(2 * np.pi * 180 * np.arange(n) / SR) * env(n, .001, .02) * .8)
def tecla(): n = int(.03 * SR); return rng.normal(0, 1, n) * env(n, .0003, .003) * .5
def whoosh(d=.45):
    n = int(d * SR); x = rng.normal(0, 1, n); t = np.arange(n) / SR
    # passa-banda que sobe (filtro de 1.ª ordem com corte variável)
    fc = 300 + 3500 * (t / d) ** 1.5; y = np.zeros(n); lp = 0; hp = 0
    for i in range(n):
        a = 1 - np.exp(-2 * np.pi * fc[i] / SR); lp += a * (x[i] - lp); hp = lp
        y[i] = hp
    y -= np.convolve(y, np.ones(64) / 64, "same")
    w = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2; return y * w / (np.abs(y).max() + 1e-9)
def sino(f=(1318.5, 1760), d=.6):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for i, fr in enumerate(f):
        s = int(i * .09 * SR); tt = t[: n - s]; y[s:] += (np.sin(2 * np.pi * fr * tt) + .3 * np.sin(2 * np.pi * fr * 2 * tt)) * env(n - s, .003, .18)
    return y / np.abs(y).max()
def brilho(): 
    n = int(.8 * SR); t = np.arange(n) / SR; y = sum(np.sin(2 * np.pi * fr * t) * env(n, .01 + i * .03, .25) for i, fr in enumerate([1568, 2093, 2637, 3136]))
    return y / np.abs(y).max()
def erro(): n = int(.28 * SR); t = np.arange(n) / SR; y = np.sign(np.sin(2 * np.pi * 220 * t)) * .4 * ((t < .1) | (t > .15)) * env(n, .002, .2); return y
def swipe(): return whoosh(.3)
LIB = {"swipe": (swipe, .16), "pop": (pop, .22), "tick": (tick, .16), "click": (click, .25), "tecla": (tecla, .12), "whoosh": (whoosh, .18), "sino": (sino, .2), "brilho": (brilho, .14), "erro": (erro, .12)}
TIPOS = {"mo01": "pop", "mo02": ["whoosh", "brilho"], "mo03": ["whoosh", "tick", "tick", "tick"], "mo04": ["erro", "whoosh"], "mo05": "pop", "mo06": "whoosh", "mo07": "pop",
         "mo08": ["whoosh", "TECLAS", "brilho"], "mo09": ["click", "sino"], "mo10": "pop", "mo11": "pop", "mo12": "whoosh", "mo13": "pop", "mo14": "tick", "mo15": "pop", "mo16": "pop", "mo17": "pop", "mo18": "click", "mo19": "brilho",
         "mo07b": "pop", "mo20": ["pop", "pop", "pop"], "mo21": ["pop", "whoosh", "tick", "sino"], "mo22": "pop"}
# voz cortada (10 ms de fade em cada junção), tratada e normalizada
f = "".join(f"[0:a]atrim={c['inicio']}:{c['fim']},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={c['fim']-c['inicio']-0.01:.3f}:d=0.01[a{i}];" for i, c in enumerate(edl))
f += "".join(f"[a{i}]" for i in range(len(edl))) + f"concat=n={len(edl)}:v=0:a=1,aresample={SR},highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=9[v]"
voz = f"{C}/som/voz_{K}.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", comum.video(P), "-filter_complex", f, "-map", "[v]", "-ac", "2", "-ar", str(SR), voz], check=True)
w = wave.open(voz); V = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
fim = max(len(V) / SR, max(j["inicio_saida"] + j["dur"] for j in jobs.values()))
M = np.zeros((int(fim * SR) + SR // 10, 2), np.float32); M[: len(V)] += V
reg = []
def poe(nome, t, ganho, pan=0.0):
    fn, g = LIB[nome]; y = fn() * g * ganho; i = int(t * SR)
    if i < 0 or i >= len(M): return
    y = y[: len(M) - i]; M[i:i + len(y), 0] += y * (1 - pan) ; M[i:i + len(y), 1] += y * (1 + pan); reg.append({"t": round(t, 3), "som": nome})
for mid, j in jobs.items():
    tipos = TIPOS[mid]
    for n, e in enumerate(j["ev"]):
        tp = tipos if isinstance(tipos, str) else tipos[min(n, len(tipos) - 1)]
        t = j["inicio_saida"] + e
        if tp == "TECLAS":
            for q in np.arange(0, 1.8, 0.085): poe("tecla", t + q + rng.uniform(-.015, .015), 1)
        elif tp == "whoosh": poe("whoosh", t - 0.2, 1)   # o whoosh acaba no momento da entrada
        else: poe(tp, t + (0.05 if tp == "pop" else 0), 1, pan=float(rng.uniform(-.15, .15)))
cam = json.load(open(f"{C}/camara_v02.json"))[K]   # transições entre takes (slide): whoosh a acompanhar o deslize
for tj, dr in zip(cam["juncoes"], cam["dirs"]): poe("swipe", tj - 0.06, 1, pan=-0.35 * dr)
pk = np.abs(M).max(); M = np.tanh(M * 1.0) if pk > 0.95 else M
out = f"{C}/som/mix_{K}_v02.wav"; ww = wave.open(out, "wb"); ww.setnchannels(2); ww.setsampwidth(2); ww.setframerate(SR)
ww.writeframes((np.clip(M, -1, 1) * 32767).astype(np.int16).tobytes()); ww.close()
json.dump({"voz": "highpass 80 Hz, compressor 2.5:1, loudnorm -14 LUFS / TP -1.5", "musica": "nenhuma", "efeitos": reg, "duracao": round(len(M) / SR, 3)}, open(f"{C}/som_v02_{K}.json", "w"), indent=0)
print(K, "efeitos:", len(reg), "duração:", round(len(M) / SR, 2), "pico:", round(float(pk), 2))
