#!/usr/bin/env python3
"""Rascunho 640px só com os cortes (para o Claude verificar). Uso: rascunho_cortes.py <pasta> <cortes.json> <h|v> <saida.mp4>"""
import comum
import sys, json, subprocess
P, C, K, OUT = sys.argv[1:5]
cs = json.load(open(C))[K]; f = []
for n, c in enumerate(cs):
    a, b = c["inicio"], c["fim"]; d = b - a
    f.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=640:-2[v{n}];"
             f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={d-0.01:.3f}:d=0.01[a{n}];")
f.append("".join(f"[v{n}][a{n}]" for n in range(len(cs))) + f"concat=n={len(cs)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", comum.video(P), "-filter_complex", "".join(f),
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-c:a", "aac", OUT], check=True)
