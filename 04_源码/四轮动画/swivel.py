from math import sin,cos,pi,ceil
from story import story, END, FPS
import numpy as np
# centimetres. Two passive trailing casters and a 195 mm drive track.
PIVOT=9.60
TRAIL=.65
R=1.45
DRIVE=9.75
def geometry(m):
 for side in (-1,1):
  x=PIVOT*side
  m.disc(1.30,.55,(x,0,6.08),'25413d',bevel=.14)
  m.disc(1.05,.36,(x,0,5.78),'d5c6a3',bevel=.08)
  m.disc(.56,1.62,(x,0,4.20),'cedcdc',bevel=.04)
  # spring guides
  for h in np.linspace(4.49,5.57,5):m.disc(.84,.16,(x,0,h),'d29a55',bevel=.055)
  m.disc(1.02,.36,(x,0,4.08),'384c48',bevel=.11)
  m.disc(.73,.16,(x,0,3.96),'a2bab2',bevel=.04)
def components(Mesh,rot):
 # One fixed-height fork with a free vertical pivot. Axle trails the pivot.
 m=Mesh()
 m.disc(.875,.42,(0,0,3.58),'a0bbb7',bevel=.1)
 m.box((-.24,0,3.48),(1.67,1.78,.26),'bbcdbe')
 for k in (-1,1):
  m.box((-.477,k*.755,2.42),(.85,.25,2.09),'cdd9c6',rot(.172,1))
  m.disc(.477,.25,(-TRAIL,k*.625,R),'cdd9c6',rot(-k*pi/2,0),.05,36)
  m.disc(.29,.16,(-TRAIL,k*.868,R),'e7b06e',rot(-k*pi/2,0),.03,6)
  m.disc(.16,.06,(-TRAIL,k*1.023,R),'586a62',rot(-k*pi/2,0),.02,24)
 m.disc(.18,1.83,(-TRAIL,-.92,R),'303c41',rot(-pi/2,0))
 fork=m.output()
 m=Mesh()
 m.lathe([(0,-.49),(1.09,-.49),(1.31,-.43),(1.407,-.30),(R,-.18),(R,.18),(1.407,.30),(1.31,.43),(1.09,.49),(0,.49)],'384445',R=rot(-pi/2,0),sides=64)
 for j in [-1,1]:
  m.disc(.923,.108,(0,j*.481,0),'f9b459',rot(-j*pi/2,0),.047,42)
  m.disc(.605,.061,(0,j*.573,0),'353f43',rot(-j*pi/2,0),.022,42)
 for i in range(16):
  f=2*pi*i/16
  m.box((1.435*cos(f),0,1.435*sin(f)),(.025,.65,.105),'5b6868',rot(-f,1))
 return fork,m.output()

def simulate():
 # Integrate no-side-slip rolling at each caster axle. During a pivot, axle
 # speed and caster yaw follow the local velocity of each bearing.
 table=[]
 for frame in range(int(FPS*END)):
  s=story(frame/FPS)
  if frame==0 or s['seg']!=old['seg']:
   wheels={-1:(0.,0.),1:(0.,0.)}
  else:
   ds=s['dist']-old['dist'];da=s['theta']-old['theta']
   steps=max(1,ceil((abs(ds)+PIVOT*abs(da))/.018))
   for side in (-1,1):
    u=ds/steps;v=da*side*PIVOT/steps
    delta,roll=wheels[side]
    for _ in range(steps):
     half=delta+.5*((-u*sin(delta)+v*cos(delta))/TRAIL-da/steps)
     delta+=(-u*sin(half)+v*cos(half))/TRAIL-da/steps
     roll+=(u*cos(half)+v*sin(half))/R
    wheels[side]=delta,roll
  old=s
  table.append(dict(wheels))
 return table
_table=simulate()
def pose(s):
 return _table[max(0,min(len(_table)-1,round(s['t']*FPS)))]
