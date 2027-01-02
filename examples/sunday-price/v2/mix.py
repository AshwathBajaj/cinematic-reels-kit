from pathlib import Path
import numpy as np,json,subprocess as sp
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
R=48000
def idx(t):return round(t*R)
def get(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-']),'<f4').astype(float)
def peak(x):return np.max(abs(x))
def rms(x):return np.sqrt(np.mean(x*x))
def save(p,x):write(p,R,np.int16(np.clip(x,-.999,.999)*32767))
voice=get('performance.wav')
music=get('piano.wav')
save('Nora.wav',voice*.7/peak(voice))
dry=np.zeros(idx(85));dry[:len(voice)]=voice*.078/rms(voice)
fx=np.zeros_like(dry)
def put(t,x):fx[idx(t):idx(t)+len(x)]+=x
def bed(start,length,skip,level):
 a=music[idx(skip):idx(skip+length)];q=np.arange(len(a))/R
 put(start,a*level/rms(a)*np.clip(np.minimum(q,length-q)/.83,0,1))
bed(38.13,6.98,0,.013);bed(69,13.95,6,.019)
rng=np.random.default_rng(37)
def noise(t,d,lo,hi,v,ramp=.02):
 q=np.arange(idx(d))/R;x=sosfilt(butter(3,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(q)))
 put(t,x*v/rms(x)*np.clip(np.minimum(q,d-q)/ramp,0,1))
def chime(t,h,v,d=.51):
 q=np.arange(idx(d))/R
 put(t,(np.sin(q*6.283*h)+.35*np.sin(6.283*q*h*2.13))*v*np.exp(-7*q/d)*np.minimum(1,q*330))
for a,b in [(0,30.25),(32,36.8),(69,75.5)]:
 q=np.arange(idx(b-a))/R;put(a,.0025*np.sin(2*np.pi*99*q)*np.clip(np.minimum(q,b-a-q)*3,0,1))
for t in [2.6,5.7,5.86,6.1,7.2,18.85,27.77,40.97,50.75,79.57,80.31]:chime(t,1195,.027)
for i in range(5):noise(9.89+i*.69,.13,89,421,.009)
chime(9.44,1295,.042,1.1);chime(9.58,1863,.03,.84)
for a in [18.42,72.62,73.03,74.39]:noise(a,.32,710,3230,.004,.1)
for a in [38.27,78.8]:noise(a,5.97 if a<50 else 4.05,410,4910,.003,.28)
for i in range(11):chime(46.73+i,693,.007,.057)
for i in [68.97,69.45,70.3]:noise(i,.198,1540,1920,.004)
save('Mix.wav',dry+fx)
print('Mix peak',peak(dry+fx))
