# junta as frases de uma narração, trata a voz e alinha as palavras: junta.py v2
import sys,json,subprocess,numpy as np,wave,whisperx
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af','atempo=1.06','-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy(),24000
sys.path.insert(0,'../voz');from textos import V
v=sys.argv[1];out=[np.zeros(2400,np.float32)];t=.1;M=[]
for i,(x,p) in enumerate(V[v]):
    a,r=rd(f'../voz/l/{v}_{i:02d}.wav');assert r==24000;a/=max(.05,np.sqrt((a[np.abs(a)>.02]**2).mean()))/.12
    k=np.where(np.abs(a)>.015)[0];a=a[max(0,k[0]-500):k[-1]+1500].copy();n=min(900,len(a));a[-n:]*=np.linspace(1,0,n);a[:200]*=np.linspace(0,1,200)
    M.append(dict(text=x,start=t,end=t+len(a)/r));z=np.zeros(int(p*r),np.float32);out+=[a,z];t+=(len(a)+len(z))/r
o=wave.open(v+'_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(24000);o.writeframes((np.clip(np.concatenate(out),-1,1)*32767).astype(np.int16).tobytes());o.close();dur=round(t*30)/30
subprocess.run(f"ffmpeg -v error -y -i {v}_raw.wav -af aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000 -ac 1 {v}_voz.wav",shell=True,check=True)
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",v+"_raw.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
m,md=whisperx.load_align_model("pt","cpu");W=[]
for s in M:   # frase a frase, para manter a numeração
    q=[w for z in whisperx.align([s],m,md,a,"cpu")["segments"] for w in z["words"]];assert len(q)==len(s["text"].split()),s
    pr=s["start"]
    r=[]
    for w in q: st=float(w.get("start",pr));en=float(w.get("end",st+.1));r.append([w["word"],round(st,2),round(en,2)]);pr=en
    W.append(r)
json.dump(dict(dur=dur,W=W),open(v+'.json','w'),ensure_ascii=False);open('w'+v[1]+'.js','w').write(f"const DUR={dur},W={json.dumps(W,ensure_ascii=False)};");print(v,dur)
