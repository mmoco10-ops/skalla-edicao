import sys,json,numpy as np,wave,subprocess
v=sys.argv[1];D=json.load(open(v+'.json'))['dur']
src=open('/home/user/skalla-edicao/scripts/som.py').read(); SR=48000; rng=np.random.default_rng(7)
exec(src[src.index("def env("):src.index("TIPOS =")])
w=wave.open(v+'_voz.wav');V=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
N=int(D*SR);M=np.zeros((N,2),np.float32);M[:min(N,len(V))]+=V[:N,None]
last={}
for n,t in sorted(json.load(open('ev_'+v+'.json')),key=lambda e:e[1]):
    if n in last and t-last[n]<.09: continue
    last[n]=t; fn,g=LIB[n]; y=fn()*g*.85; i=max(0,int((t-(.2 if n=='whoosh' else 0))*SR)); p=rng.uniform(-.15,.15); y=y[:N-i]
    M[i:i+len(y),0]+=y*(1-p);M[i:i+len(y),1]+=y*(1+p)
print('pico',np.abs(M).max()); M=np.clip(M,-1,1); o=wave.open(v+'_mix.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((M*32767).astype(np.int16).tobytes());o.close()
