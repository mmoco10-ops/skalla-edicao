import torch,time,soundfile as sf,sys,os
from qwen_tts import Qwen3TTSModel
from textos import V
torch.set_num_threads(4)
m=Qwen3TTSModel.from_pretrained("qb",device_map="cpu",dtype=torch.float32)
p=m.create_voice_clone_prompt(ref_audio="q_a.wav",ref_text="É assim que um líder perde o sábado à noite. Um: pergunta no grupo quem pode servir amanhã. Dois: ninguém responde.")
sel=sys.argv[1:]
for v,L in V.items():
    for i,(x,_) in enumerate(L):
        n=f"l/{v}_{i:02d}.wav"
        if sel and f"{v}_{i:02d}" not in sel: continue
        if not sel and os.path.exists(n): continue
        torch.manual_seed(int(time.time()) if sel else 11); t=time.time(); w,sr=m.generate_voice_clone(text=x.replace("Skalla","Scála"),language="Portuguese",voice_clone_prompt=p,max_new_tokens=int(12.5*(len(x)/11+3)))
        sf.write(n,w[0],sr); print(n,round(len(w[0])/sr,2),"em",round(time.time()-t,1),flush=True)
print("FIM")
