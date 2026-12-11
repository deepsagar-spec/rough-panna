import json,sys,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sys.path.insert(0,'../../skill/rough-panna-reel/scripts')
import music
i=json.load(open('info.json'));D=i['D'];SR=44100;N=int(D*SR);rng=np.random.default_rng(3)
tr=music.make_track(D,i['CAP'],i['SENT'])*0.8
x=np.zeros(N)
hp=butter(2,[1800,7000],'band',fs=SR,output='sos')
for k in i['KEYS']:
    n=int(0.025*SR);c=sosfilt(hp,rng.standard_normal(n))*np.exp(-np.arange(n)/SR*260)*rng.uniform(.05,.08)
    a=int(k*SR);x[a:a+n]+=c[:max(0,min(n,N-a))]
def pop(t,f,g):
    n=int(.18*SR);tt=np.arange(n)/SR;s=np.sin(2*np.pi*(f+f*0.6*np.exp(-tt*30))*tt)*np.exp(-tt*22)*g
    a=int(t*SR);x[a:a+n]+=s[:max(0,min(n,N-a))]
pop(i['SENT'],880,.18);pop(i['REPLY'],660,.16)
m=np.clip((tr+x[:len(tr)])*0.95,-1,1)
wavfile.write('audio.wav',SR,(m*32767).astype(np.int16))
