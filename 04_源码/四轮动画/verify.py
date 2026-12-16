from cut import *
from model import *
from scipy.io import wavfile
data=build()
axis=swivel.PIVOT
# Swept cylinder covering every tread, fork, axle and rotating fastener.
b=data[6][:,:3]
r=np.hypot(b[:,0],b[:,2]).max()
limit=np.hypot(swivel.TRAIL+np.hypot(b[:,0],b[:,2]),b[:,1]).max()
fk=np.hypot(data[5][:,0],data[5][:,1]).max()
limit=max(fk,limit)
print('caster tire radius',r,'fork sweep',fk,'total sweep',limit)
edge=axis-limit
print('front sensor clearance (mm)',10*(edge-7.025),'inner chassis',10*(edge-6.92),'envelope',2*(axis+limit)*10)
assert edge>7.025 and axis+limit<12 and r<=1.45001
big=data[4][:,:3]
rad=np.hypot(big[:,0],big[:,2]).max()
print('drive radius',rad)
assert abs(rad-3)<.01
seen=[]
for i in range(int(END*FPS)):
 s=story(i/FPS)
 if s['seg']==0 and (not seen or L[s['now']]!=seen[-1]):seen.append(L[s['now']])
 if s['action']=='转':assert np.allclose(s['p'],P[s['now']])
 if s['action']=='走':
  a=s['theta'];v=P[s['coming']]-s['p']
  assert abs(np.dot(v,[sin(a),-cos(a)]))<1e-5
 for key,(yaw,step) in swivel.pose(s).items():
  assert np.isfinite(yaw) and np.isfinite(step)
assert seen==L+[L[0]]
print('all route and caster frames OK')
samplerate,a=wavfile.read('cues.wav')
assert len(a)==43*samplerate and np.max(np.abs(a[:5*samplerate]))==0
print('cue track',len(a)/samplerate,'s')
