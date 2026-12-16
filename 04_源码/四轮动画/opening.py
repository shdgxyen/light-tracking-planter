from cut import *
# First five seconds present the hardware in two views, then the original route.
def intro(renderer,t):
 s=story(0.)
 leftW=818; rightW=1920-leftW
 img=Image.new('RGB',(W,H),'#152d2b')
 f=smooth(t/5.)
 s.update(seg=3,p=(15,0),t=0.,theta=0.,dist=0.,zoom=105.-6.*f,az=35.-16*f,el=17.-6*f)
 left=renderer.render(s)
 img.paste(left.crop((W//2-leftW//2,145,W//2+leftW//2,933)),(0,145))
 elev=-62.-28.*smooth(t/2.5)
 s.update(seg=4,p=(0.,0.),zoom=73.0-4.*smooth(t/2.0),az=0.,el=elev)
 right=renderer.render(s)
 img.paste(right.crop((W//2-rightW//2,145,W//2+rightW//2,933)),(leftW,145))
 d=ImageDraw.Draw(img)
 title(d,72,72,'四轮移动花盆',55,'bold')
 title(d,1846,75,'底盘仰视图     /     车头向右',32,'med',pale,'rm')
 d.line((leftW,145,leftW,932),fill='#587a70',width=2)
 m,eye=view(*((0.,0.,3.8),s['zoom'],s['az'],s['el']),W/H)
 def project(x,y,z):
  p=m@np.array([x,y,z,1.])
  return (round(leftW+rightW/2+W/2*p[0]),round(H/2-H/2*p[1]))
 def leader(spot,xy,text,side,c):
  sx,sy=project(*spot);x,y=xy
  # horizontal callout with a diagonal last section
  anchor='lm' if side>0 else 'rm'
  title(d,x,y,text,35,'bold',c,anchor)
  q0=x+(5 if side>0 else -5)
  q1=x+(124 if side>0 else -124)
  d.line([(q0,y+32),(q1,y+32),(sx,sy)],fill=c,width=3,joint='curve')
  d.ellipse((sx-9,sy-9,sx+9,sy+9),fill=c,outline='#132624',width=2)
 # Camera looks at the underside. Vehicle left appears below center.
 leader((0,-9.75,.05),(895,215),'驱动轮',1,mint)
 leader((0,9.75,.05),(1842,797),'驱动轮',-1,mint)
 leader((-10.25,0,.05),(880,650),'万向轮',1,yellow)
 leader((8.95,0,.05),(1864,367),'万向轮',-1,yellow)
 ox,oy=project(.15,0,1.35)
 arrow(d,ox,oy,0.,1.02)
 caption(d,'左右两只大轮分别由电机驱动，负责前进和转向' if t<2.38 else '前后各有一只小万向轮，支撑花盆，转弯时跟着调整方向')
 return img
def frame(renderer,t):
 if t<5:return intro(renderer,t)
 st=story(t-5)
 return compose(renderer.render(st),st)
if __name__=='__main__':
 r=Renderer(W,H)
 for k in sys.argv[1:]:
  frame(r,float(k)).save('preview'+k+'.jpg',quality=94,subsampling=0)
