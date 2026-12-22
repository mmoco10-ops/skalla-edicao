"""Parede sem pessoas (mediana dos momentos em que cada ponto está livre). Correr dentro da pasta final: grava parede.npz"""
import subprocess,numpy as np,cv2
st=14
def ler(p,pix,c):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f"select='not(mod(n,{st}))'",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt',pix,'-'],stdout=subprocess.PIPE).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,1080,1920,c)
v=ler('base.mp4','rgb24',3);a=ler('alfa.mkv','gray',1)[...,0];n=min(len(v),len(a));print(n)
v=v[:n,:760];a=a[:n,:760]
k=np.ones((25,25),np.uint8)
livre=np.stack([cv2.dilate(x,k)<4 for x in a]);cont=livre.sum(0)
P=np.zeros((760,1920,3),np.float32)
for y in range(0,760,40):
    m=np.ma.MaskedArray(v[:,y:y+40],np.broadcast_to(~livre[:,y:y+40,:,None],v[:,y:y+40].shape))
    P[y:y+40]=np.ma.median(m,0).filled(0)
falta=(cont<3)
# drift de luz e de câmara
for i in (0,n//4,n//2,3*n//4,n-1):
    q=livre[i]&~falta; d=v[i][q].astype(float)-P[q]; print(i,d.mean(0).round(1),d.std(0).round(1))
np.savez_compressed('parede.npz',P=P,falta=falta)

