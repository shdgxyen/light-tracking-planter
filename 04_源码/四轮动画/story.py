from math import pi,atan2,cos,sin
import numpy as np
L="A1 A2 A3 A4 A5 A6 B6 C6 C5 B5 B4 C4 C3 B3 B2 C2 C1 B1".split()
P=np.array([(-75+30*(int(n[1])-1),30-30*'ABC'.index(n[0])) for n in L],float)
def clamp(v):return min(1,max(0,v))
def smooth(t):
 t=clamp(t)
 return t*t*(3-2*t)
def ease(t,r=.25):
 t=clamp(t)
 return (.5*t*t/r if t<r else (1-r-.5*(1-t)**2/r if t>1-r else t-r/2))/(1-r)
def nearest(a,b):return (b-a+pi)%(2*pi)-pi
FPS=30
T1=17.;T2=25.;END=38.
def story(t):
 i=0;a=0.;x,y=P[0];dist=0.;trail=0.;action='停';segment=0
 state={};travelled=0
 def add(dt,which,target=None):
  nonlocal i,a,x,y,dist,trail,action,travelled
  ta=travelled;travelled+=dt
  if t<ta:return
  f=ease((t-ta)/dt)
  if which=='走':
   dx,dy=P[target]-P[i]
   x+=dx*f;y+=dy*f
   dist+=30*f
   trail+=(1 if target==(i+1)%18 else -1)*f
   action='走'
   if f>=1:i=target
  elif which=='转':
   a+=target*smooth(f);action='转'
  else:action='停'
  state.update(fr=f,phase=which,now=i,coming=target if which=='走' else i)
 if t<T1:
  add(.85,'停')
  for j in range(18):
   add(.535,'走',(j+1)%18)
   add(.077,'停')
   off=P[(j+2)%18]-P[(j+1)%18]
   theta=nearest(a,atan2(off[1],off[0]))
   if abs(theta)>.01:add(.37,'转',theta)
  add(.694,'停')
 elif t<T2:
  segment=1
  x,y=P[4];i=4;travelled=T1;trail=4.
  add(.35,'停');add(1.92,'走',5);add(.57,'停')
  add(2.21,'转',-pi/2)
  add(.4,'停');add(1.91,'走',6);add(.64,'停')
 else:
  segment=2
  x,y=P[2];i=2;travelled=T2;trail=2.
  add(1.12,'停');add(1.11,'走',3);add(.41,'停');add(1.11,'走',4)
  add(2.15,'停');add(1.50,'转',pi)
  for j in [3,2,1,0]:
   add(.786,'走',j);add(.19,'停')
  add(1.696,'停')
 state.update(seg=segment,theta=a,dist=dist,p=(x,y),trail=trail,action=action,t=t)
 return state
def cam(s):
 t=s['t']
 if s['seg']==0:return ((0.,0.,0.),222.5,0.,90.)
 if s['seg']==1:
  x,y=s['p']
  return ((.51*x+.49*66, .61*y+.39*23,15.6-3.1*smooth((t-22.1)/2.5)), 97.-4*smooth((t-17)/5)+4*smooth((t-22)/3), 29.-13.*smooth((t-17)/8), 38.+9.*smooth((t-17)/8))
 return ((0.,27.,-2.8),196.,0.,36.+3.*smooth((t-T2)/12))
def view(target,width,angle,elev,aspect):
 b=angle*pi/180;e=elev*pi/180;direction=np.array([sin(b)*cos(e),-cos(b)*cos(e),sin(e)])
 right=np.array([cos(b),sin(b),0]);up=np.cross(direction,right)
 m=np.eye(4);m[:3,:3]=np.array([right*2/width,up*2/width*aspect,-direction/240.])
 m[:3,3]=-m[:3,:3]@np.array(target)
 return m,direction
if __name__=='__main__':
 for sec in np.arange(.0,END,.25):
  q=story(sec);print(sec,q['action'],L[q['now']],round(q['trail'],2),round(q['theta']*180/pi,2))
