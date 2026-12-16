import numpy as np, math
from math import pi,cos,sin,sqrt
import foliage,swivel
def rot(a,axis=2):
 c,s=cos(a),sin(a)
 r=np.eye(3);i,j=(axis+1)%3,(axis+2)%3
 r[i,i]=r[j,j]=c;r[i,j]=-s;r[j,i]=s
 return r
def transform(p=(0,0,0),r=np.eye(3)):
 m=np.eye(4);m[:3,:3]=r;m[:3,3]=p;return m
def rgb(s):
 return np.array(tuple(bytes.fromhex(s)),float)/255.
def unit(n):return n/np.maximum(1e-6,np.linalg.norm(n,axis=-1,keepdims=True))
def triangulate(v):
 a,b,c,d=v[:-1,:-1],v[:-1,1:],v[1:,1:],v[1:,:-1]
 return np.stack([a,b,c,a,c,d],axis=2).reshape(-1,9)
class Mesh:
 def __init__(self):self.ar=[]
 def add(self,p,n,col,center=(0,0,0),R=np.eye(3)):
  x=np.empty((*p.shape[:-1],9))
  x[...,:3]=p@R.T+center;x[...,3:6]=n@R.T
  x[...,6:]=rgb(col) if isinstance(col,str) else col
  self.ar.append(triangulate(x) if x.ndim>2 else x)
 def lathe(self,profile,col,center=(0,0,0),R=np.eye(3),sides=96):
  u=np.linspace(0,2*pi,sides+1)
  xy=np.stack((np.cos(u),np.sin(u),u*0),axis=-1)[None,:,:]
  p=np.asarray(profile)
  delta=unit(np.diff(p,axis=0))
  tang=unit(np.concatenate((delta[:1],delta[:-1]+delta[1:],delta[-1:])))
  vz=np.array([0.,0.,1.])[None,None,:]
  pts=p[:,0,None,None]*xy+p[:,1,None,None]*vz
  n=tang[:,1,None,None]*xy-tang[:,0,None,None]*vz
  self.add(pts,n,col,center,R)
 def disc(self,r,h,origin,color,R=np.eye(3),bevel=.05,sides=64):
  d=min(bevel,r*.45,h*.49)
  self.lathe([(0,0),(r-d*1.1,0),(r-.28*d,.28*d),(r,d),(r,h-d),(r-.28*d,h-.28*d),(r-d*1.1,h),(0,h)],color,origin,R,sides)
 def box(self,p,dim,col,R=np.eye(3)):
  for a in range(3):
   i,j=(a+1)%3,(a+2)%3
   for sign in [1,-1]:
    x=np.zeros((2,2,3));x[:,:,a]=dim[a]*.5*sign;x[:,:,i]=np.array([[-.5,.5]])*dim[i];x[:,:,j]=np.array([[-.5],[.5]])*dim[j]
    n=np.zeros_like(x);n[:,:,a]=sign
    self.add(x,n,col,p,R)
 def ball(self,ctr,r,col,sides=10):
  v,u=np.meshgrid(np.linspace(0,pi,sides//2+1),np.linspace(0,pi*2,sides+1))
  n=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],axis=-1)
  self.add(n*r,unit(n/np.array(r)),col,ctr)
 def output(self):return np.ascontiguousarray(np.concatenate(self.ar),dtype='f4')
def build():
 m=Mesh()
 m.box([0,0,-2.38],[1000,1000,.2],"203c36")
 backdrop=m.output()
 m=Mesh()
 m.box((0,0,-1.45),(179.9,89.9,1.65),'b99261')
 m.box((0,0,-.37),(180.0,90,.7),'e1dac7')
 m.add(np.array([[[ -90,-45,0.],[90,-45,0.]],[[-90,45,0.],[90,45,0.]]]),np.array([0.,0.,1.]),'faf9ef')
 stage=m.output()
 m=Mesh()
 # The short bottom part fits between the two independent drive wheels.
 m.disc(6.92,4.62,(0,0,1.56),'223438',bevel=.44)
 m.disc(6.38,.14,(0,0,1.47),'2b4341',bevel=.05)
 m.disc(5.77,.115,(0,0,1.37),'233735',bevel=.035)
 for k in range(8):
  a=(k+.5)*pi/4
  m.disc(.18,.09,(5.99*cos(a),5.99*sin(a),1.42),'a5b9ad',sides=6)
 for j in (-1,1):
  m.disc(1.29,3.1,(0,j*5.17,3.),'add0ba',rot(-j*pi/2,0),.09,40)
  m.disc(.54,.60,(0,j*8.07,3.),'959885',rot(-j*pi/2,0),.045,24)
  m.box((0,j*7.28,4.98),(2.84,1.87,2.5),'264442')
  for i in [-1,1]:
   m.disc(.14,.10,(i*1.1,j*7.27,3.69),'cdd7ca',sides=6)
 for j in range(-3,4):
  m.box((-2.02,j*.512,1.30),(2.7,.195,.11),'132424')
 swivel.geometry(m)
 m.disc(9.85,.62,(0,0,6.1),'142329',bevel=.29)
 m.lathe([(0,6.64),(10.43,6.64),(10.8,6.7),(11.06,6.94),(11.14,7.3),(11.12,7.74),(11.03,7.99),(10.83,8.14),(10.46,8.23),(9.5,8.23),(0,8.23)],'f3efdd',sides=128)
 m.disc(11.175,.24,(0,0,7.1),'0d504a',bevel=.1,sides=128)
 m.disc(9.98,.2,(0,0,8.23),'24514a',bevel=.1,sides=96)
 m.disc(8.02,.23,(0,0,8.42),'172c2a',bevel=.1)
 m.disc(7.38,.28,(0,0,8.6),'ddbb8d',bevel=.07)
 under=m.ar.copy();m=Mesh()
 # Shallow terracotta saucer and pot with a tapered wall, lip and glaze.
 m.lathe([(0,8.75),(6.17,8.75),(6.49,8.86),(6.7,9.05),(6.92,9.82),(6.93,10.04),(6.75,10.19),(6.47,10.17),(6.2,9.42),(0,9.42)],'b25937')
 m.lathe([(0,9.4),(4.57,9.4),(4.82,9.67),(5.91,16.83),(6.1,17.42),(6.05,18),(5.82,18.12),(0,18.12)],'d27849')
 m.lathe([(0,17.12),(6.08,17.12),(6.36,17.32),(6.43,18.68),(6.34,18.85),(6.16,18.94),(5.83,18.94),(5.62,18.76),(5.60,17.8)],'e08a53')
 m.disc(5.66,.24,(0,0,18.15),'4b3024',bevel=.05)
 rng=np.random.default_rng(31)
 for i in range(205):
  x,y=rng.uniform(-5.35,5.35,2)
  if x*x+y*y>5.35**2:continue
  m.ball([x,y,18.4],rng.uniform([.11,.08,.05],[.35,.28,.17]),rng.choice(['533222','67422e','9b7657','50392b','493424','a08a68','7e5741']),8)
 # Probe on a short vertical mast. Lens sits above the canopy.
 x,y=-6.6,5.68
 m.disc(.54,.7,(x,y,8.43),'233133')
 m.disc(.16,25.45,(x,y,8.69),'405555',sides=20)
 m.disc(.28,1.1,(x,y,33.24),'192b2b',sides=20)
 m.disc(.91,.46,(x,y,34.25),'eae5cb',bevel=.16,sides=36)
 m.disc(.72,.21,(x,y,34.7),'254748',sides=36)
 m.ball((x,y,34.85),(.45,.45,.2),'98dbed',20)
 upper=m.output();m=Mesh();m.ar=under
 # underside line finder
 m.box((6,0,.83),(2.05,6.3,.5),'101d21')
 for i in [-1,1]:
  m.box((6.0,i*2.15,1.53),(.5,.5,1.22),'212725')
  m.ball((6.1,i*3.05,.88),.14,'f14421')
 for j in range(8):
  m.box((6,(j-3.5)*.8,.53),(.77,.53,.15),'adb4ac')
  for k in [-1,1]:m.disc(.136,.12,(6+k*.195,(j-3.5)*.8,.387),'587580' if k<0 else '142122',sides=18)
 # Forward orange nose and speed markings.
 for j in range(-8,9):
  a=j*pi/155
  m.box((11.12*cos(a),11.12*sin(a),7.345),(.17,.26,.68),'fe7320',rot(a))
 for i in [-1,1]:
  m.box([8.94,i*.88,8.48],[2.7,.77,.15],'ff8c25',rot(-i*.78))
  m.disc(.34,.12,(-8.54,i*1.25,8.43),'79edbd' if i>0 else 'f7bc49')
 rover=m.output()
 leaves=foliage.build();leaves[:,2]+=18.36
 m=Mesh()
 # axle along +Y, tread blocks around a 60 mm wheel
 m.lathe([(0,-1.19),(2.1,-1.19),(2.7,-1.18),(2.91,-1),(2.96,-.74),(2.96,.74),(2.91,1),(2.7,1.18),(2.1,1.19),(0,1.19)],'222c2e',R=rot(-pi/2,0))
 for s in [-1,1]:
  r=rot(-s*pi/2,0)
  m.disc(1.92,.22,(0,s*1.13,0),'e4ddca',r,.08)
  m.disc(1.57,.08,(0,s*1.352,0),'153e37',r,.04)
  m.disc(.61,.13,(0,s*1.435,0),'ddc9a6',r,.04)
  m.disc(.39,.12,(0,s*1.57,0),'384a47',r,.02,6)
  for j in range(5):
   a=j*2*pi/5
   m.box((1.05*cos(a),s*1.45,1.05*sin(a)),(1.04,.1,.26),'ff7b23' if not j else 'd8d5bb',rot(-a,1))
 for j in range(28):
  a=j*pi/14
  m.box((2.93*cos(a),0,2.93*sin(a)),(.13,1.93,.38),'354245',rot(-a,1))
 wheels=m.output()
 return backdrop,stage,rover,leaves,wheels,*swivel.components(Mesh,rot),upper
