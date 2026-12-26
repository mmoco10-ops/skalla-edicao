import numpy as np,soundfile as sf,json,subprocess
from kokoro_onnx import Kokoro
D="../voz/"
# (texto, pausa depois)
L=[("É assim que um líder perde o sábado à noite.",.45),("Um: pergunta no grupo quem pode servir amanhã.",.4),("Dois: ninguém responde.",.75),("Três: às onze e quarenta e sete, alguém avisa que não pode.",.45),("Quatro: começa tudo de novo.",.7),("E se a escala já estivesse pronta?",.5),("Com o Skalla, a inteligência artificial propõe.",.25),("O líder aprova.",.35),("E cada pessoa recebe a sua no WhatsApp.",.5),("O sábado à noite volta a ser seu.",.5),("Trinta dias grátis, sem cartão. O link está na bio.",1.3)]
k=Kokoro(D+"k.onnx",D+"voices.bin"); out=[np.zeros(int(.25*24000),np.float32)]; t=.25; M=[]
for x,p in L:
    a,r=k.create(x,voice="pm_alex",speed=1.02,lang="pt-br"); i=np.where(np.abs(a)>.01)[0]; a=a[max(0,i[0]-480):i[-1]+1400]
    n=min(600,len(a)); a[-n:]*=np.linspace(1,0,n); M.append(dict(text=x,start=t,end=t+len(a)/r)); out+= [a,np.zeros(int(p*r),np.float32)]; t+=len(a)/r+int(p*r)/r
sf.write("raw.wav",np.concatenate(out),24000); json.dump(M,open("linhas.json","w"),ensure_ascii=False)
subprocess.run("ffmpeg -v error -y -i raw.wav -af aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000 -ac 1 voz.wav",shell=True,check=True); print(t)
