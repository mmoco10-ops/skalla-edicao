#!/usr/bin/env python3
"""Transcrição PT com tempo por palavra (WhisperX, CPU).
Uso: transcrever.py <audio16k.wav> <saida.json> [modelo=large-v3]"""
import sys, json, time, whisperx
audio_p, out, modelo = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "large-v3")
t0 = time.time()
termos = "Skalla, WhatsApp, Mariana, Pedro, escalas, voluntários, igreja."
m = whisperx.load_model(modelo, "cpu", compute_type="int8", language="pt",
                        asr_options={"initial_prompt": termos})
audio = whisperx.load_audio(audio_p)
r = m.transcribe(audio, batch_size=8, language="pt")
al, meta = whisperx.load_align_model(language_code="pt", device="cpu")
r = whisperx.align(r["segments"], al, meta, audio, "cpu", return_char_alignments=False)
segs = [{"inicio": s["start"], "fim": s["end"], "texto": s["text"].strip(),
         "palavras": [{"p": w["word"], "i": w.get("start"), "f": w.get("end"), "conf": w.get("score")} for w in s.get("words", [])]}
        for s in r["segments"]]
json.dump({"modelo": modelo, "segundos_cpu": round(time.time() - t0), "segmentos": segs}, open(out, "w"), ensure_ascii=False, indent=1)
with open(out.replace(".json", ".txt"), "w") as f:
    for s in segs:
        m_, x = divmod(s["inicio"], 60); f.write(f"[{int(m_)}:{x:05.2f}] {s['texto']}\n")
print("ok", round(time.time() - t0), "s")
