import json,subprocess,numpy as np,whisperx
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","raw.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
m,md=whisperx.load_align_model("pt","cpu"); r=whisperx.align(json.load(open("linhas.json")),m,md,a,"cpu")
W=[[(w["word"],round(w.get("start",-1),2),round(w.get("end",-1),2)) for w in s["words"]] for s in r["segments"]]
json.dump(W,open("palavras.json","w"),ensure_ascii=False)
for w in W: print(w)
