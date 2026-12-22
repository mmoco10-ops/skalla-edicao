"""Onde está o vídeo de trabalho de cada projeto (projeto.json -> ficheiros[0].trabalho; projetos antigos: skallavideo.MOV)."""
import json, os
def video(P):
    f = json.load(open(f"{P}/_CLAUDE/projeto.json"))["ficheiros"][0]
    return os.path.join(P, f.get("trabalho") or "skallavideo.MOV")
def alfa(P):
    f = json.load(open(f"{P}/_CLAUDE/projeto.json"))["ficheiros"][0]
    return os.path.join(P, f.get("alfa") or "_CLAUDE/alfa_v01.mkv")
def plano_cfg(P):
    """opções próprias de cada vídeo (projeto.json -> 'montagem')"""
    return json.load(open(f"{P}/_CLAUDE/projeto.json")).get("montagem", {})
