import numpy as np,wave
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from story import *
r=48000;t=np.arange(int(END*r))/r
y=np.zeros_like(t)
def beep(st,hz,d,vol):
 a=int(st*r);x=np.arange(int(d*r))/r
 snd=np.exp(-6*x/d)*(1-np.exp(-x*390))*(np.sin(2*pi*hz*x)+.2*np.sin(2*pi*hz*2.002*x))
 y[a:a+len(x)]+=snd*vol
times=np.arange(0.,END,1/160)
qs=[story(tt) for tt in times]
for n,st in enumerate(qs[1:],1):
 old=qs[n-1]
 if st['now']!=old['now'] and old['seg']==st['seg']:
  if st['now']==0 or (st['now']==4 and st['seg']==2):
   beep(times[n],659,.59,.097);beep(times[n]+.14,988,.80,.082)
  else:
   beep(times[n],698 if st['seg'] else (494+22*st['now']),.32,.048)
for st in [19.84,30.89]:
 beep(st,392,.5,.049)
 # small cue when drive changes direction
 beep(st+.13,493.88,.5,.05)
seq=np.array([s['dist'] for s in qs]);heading=np.array([s['theta'] for s in qs])
for data in (seq,heading):
 for xx in (17,25):
  b=int(xx*160);data[b:]-=data[b]-data[b-1]
v=np.minimum(1.,abs(np.gradient(seq)*160)/16.)
u=np.minimum(1.,abs(np.gradient(heading)*160)/1.9)
m=np.sqrt(v*v+.74*u*u)
env=np.interp(t,times,m)
phase=np.cumsum(2*pi*(143+env*67)/r)
noise=sosfilt(butter(2,[250,1300],fs=r,btype='bandpass',output='sos'),np.random.default_rng(54).standard_normal(t.shape))
y+=env*(np.sin(phase)*.006+np.sin(phase*2.01)*.003+noise*.012)
a=np.r_[np.zeros(5*r),y*1.4]
a=np.clip(a*.91/max(.8,np.amax(np.abs(a))),-.97,.97)
wavfile.write('cues.wav',r,(a*32767).astype(np.int16))
