#!/usr/bin/env python3
"""Recorte de pessoas (RobustVideoMatting, CPU): grava a máscara (alfa) como vídeo cinzento.
Uso: recortar.py <video> <saida_alfa.mkv> [resnet50|mobilenetv3] [inicio_s] [dur_s]"""
import sys, time, subprocess, numpy as np, torch
sys.path.insert(0, "/home/user/ferramentas/rvm")
from model import MattingNetwork
vid, out = sys.argv[1], sys.argv[2]; var = sys.argv[3] if len(sys.argv) > 3 else "resnet50"
ss = sys.argv[4] if len(sys.argv) > 4 else "0"; dur = sys.argv[5] if len(sys.argv) > 5 else None
torch.set_num_threads(4)
m = MattingNetwork(var).eval(); m.load_state_dict(torch.load(f"/home/user/ferramentas/rvm/rvm_{var}.pth", map_location="cpu"))
W, H = 1920, 1080
cmd = ["ffmpeg", "-v", "error", "-ss", ss] + (["-t", dur] if dur else []) + ["-i", vid, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
src = subprocess.Popen(cmd, stdout=subprocess.PIPE)
dst = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "ffv1", out], stdin=subprocess.PIPE)
rec = [None] * 4; n = 0; t0 = time.time()
with torch.no_grad():
    while True:
        b = src.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        x = torch.from_numpy(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).permute(2, 0, 1)[None].float() / 255
        fgr, pha, *rec = m(x, *rec, downsample_ratio=0.25)
        dst.stdin.write((pha[0, 0].clamp(0, 1) * 255).byte().numpy().tobytes()); n += 1
        if n % 150 == 0: print(n, round(n / (time.time() - t0), 2), "fps", flush=True)
dst.stdin.close(); dst.wait(); print("ok", n, "frames", round(time.time() - t0), "s")
