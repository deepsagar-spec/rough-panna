"""Music + pencil and page-flip sounds for an episode. Usage: python3 audio.py <episode dir> <out.wav>  (run render.js full first)."""
import json,sys,os,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','skill','rough-panna-reel','scripts'))
import music
import os
D0=sys.argv[1]
info=json.load(open(os.path.join(D0,'info.json')));D=info['D'];ts=info['t']
SR=44100;N=int(SR*D);t=np.arange(N)/SR;rng=np.random.default_rng(9)
act=np.array(json.load(open(os.path.join(D0,'activity.json'))),float)
fr=np.minimum((t*30).astype(int),len(act)-1)
on=np.clip((act[fr]-1)/3.0,0,1);k=int(0.03*SR);g=np.convolve(on,np.ones(k)/k,'same')
noise=sosfilt(butter(2,[2500,6500],'band',fs=SR,output='sos'),rng.standard_normal(N))
st=np.zeros(N);p=0
while p<N:
    L=int(SR*rng.uniform(.06,.16));gap=int(SR*rng.uniform(.02,.07));st[p:p+L]=np.hanning(L)[:max(0,min(L,N-p))];p+=L+gap
x=noise*g*st*0.016
for s in ts:
    n=int(.7*SR);tt=np.arange(n)/SR
    lo=sosfilt(butter(2,[400,3500],'band',fs=SR,output='sos'),rng.standard_normal(n));e=np.sin(np.pi*np.clip(tt/.62,0,1))**2
    sn=np.zeros(n);kk=int(.56*SR);sn[kk:kk+900]=rng.standard_normal(900)*np.exp(-np.arange(900)/120)
    sn=sosfilt(butter(2,[1500,6000],'band',fs=SR,output='sos'),sn)
    i=int(s*SR);m=max(0,min(n,N-i));x[i:i+m]+=(lo*e*.07+sn*.035)[:m]
track=music.make_track(D,ts[-1],ts[2])
mix=np.clip((track+x[:len(track)])*0.95,-1,1)
wavfile.write(sys.argv[2],SR,(mix*32767).astype(np.int16))
