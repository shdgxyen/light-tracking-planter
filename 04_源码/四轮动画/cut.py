from renderer import *
import subprocess,sys,time
W,H=1920,1080
white='#fffbef'; mint='#7defc8'; pale='#c2dbd2';yellow='#ffb660';ink='#142d28';rail='#28594f';red='#ff8a3d'
def title(draw,x,y,txt,size=44,style='bold',color=white,anchor='lm',**kw):
 draw.text((round(x),round(y)),txt,font=font(size,style),fill=color,anchor=anchor,**kw)
def poly(d,x,y,a,pts,c):
 s=np.array([cos(a),-sin(a)]);u=np.array([-sin(a),-cos(a)])
 d.polygon([tuple(np.round(np.array([x,y])+i*s+j*u)) for i,j in pts],fill=c)
def arrow(d,x,y,a,ss):
 poly(d,x,y,a,[(24*ss,0),(-18*ss,24*ss),(-10*ss,0),(-18*ss,-24*ss)],'#fffdf2')
 poly(d,x,y,a,[(17*ss,0),(-12*ss,17*ss),(-6*ss,0),(-12*ss,-17*ss)],'#ff7521')
def common(d,num,txt,offset=155):
 title(d,offset,73,'%02d'%num,51,'num',mint)
 d.line((offset+84,51,offset+84,96),fill='#7faaa0',width=2)
 title(d,offset+117,72,txt,52)
def caption(d,t,y=1002):title(d,960,y,t,43,'med',white,'mm')
def dial(d,s):
 # Orthographic cutaway. Standard right wheel is on local -Y, with reverse during right turn.
 t=s['t'];a=s['theta'];x=1644;y=505;r=123;ph=s['phase']
 title(d,x,217,'四轮底盘',36,'med',white,'mm')
 title(d,x,272,'大轮驱动，小轮随动',28,'med',pale,'mm')
 # depict fixed path, centered on moving chassis.
 X=x+(75-s['p'][0])*9;Y=y-(30-s['p'][1])*9
 lim=(1420,310,1869,689)
 if Y>=lim[1]:d.line((lim[0],Y,min(X,lim[2]),Y),fill=rail,width=10)
 if X<lim[2]:d.line((X,max(lim[1],Y),X,lim[3]),fill=rail,width=10)
 if X<lim[2]-20 and Y>lim[1]+19:d.rectangle([X-28,Y-28,X+28,Y+28],fill='#659085')
 d.ellipse((x-r,y-r,x+r,y+r),fill='#294e45',outline='#80b1a0',width=3)
 d.ellipse((x-r+14,y-r+14,x+r-14,y+r-14),outline='#43695e',width=2)
 d.ellipse((x-8,y-8,x+8,y+8),fill=white)
 poly(d,x,y,a,[(61,0),(22,21),(31,0),(22,-21)],yellow)
 for side,(yaw,roll) in swivel.pose(s).items():
  ux=x+cos(a)*side*104
  uy=y-sin(a)*side*104
  b=a+yaw
  # Small free casters trail the pivot. Both rotate into the arc on a turn.
  d.ellipse((ux-18,uy-18,ux+18,uy+18),fill='#5b6e68',outline='#cfe1d8',width=2)
  poly(d,ux,uy,b,[(-29,14),(13,14),(13,-14),(-29,-14)],'#ffcb83')
  poly(d,ux,uy,b,[(-27,10),(11,10),(11,-10),(-27,-10)],'#10221f')
  for j in range(4):
   z=-21+9*j
   poly(d,ux,uy,b,[(z-2,-8),(z+2,-8),(z+2,8),(z-2,8)],'#69746c')

 # moving tread and both direction arrows
 for u in [-1,1]:
  def strip(lo,hi,w,c):poly(d,x,y,a,[(lo,u*116-w),(hi,u*116-w),(hi,u*116+w),(lo,u*116+w)],c)
  strip(-45,45,24,'#d3deda');strip(-42,42,21,'#0b1e1d')
  for j in range(7):
   z=(-36+j*12)
   strip(z-2,z+2,18,'#3f5d55')
  if ph in ['转','走']:
   sign=1 if ph=='走' else u
   poly(d,x,y,a,[(sign*i,u*116+j) for i,j in [(-30,-4),(10,-4),(10,-13),(32,0),(10,13),(10,4),(-30,4)]],mint if sign==1 else yellow)
 if t<19.27:line,info='两只大轮向前滚动','沿线直行'
 elif t<19.84:line,info='四轮停下','对准格心'
 elif t<22.05:line,info='左大轮向前，右大轮向后','原地右转  %d°'%round(abs(a*180/pi))
 elif t<22.45:line,info='对准下一段线','已右转 90°'
 elif t<24.36:line,info='两只大轮向前滚动','沿线直行'
 else:line,info='四轮停下','到达 B6'
 title(d,x,770,info,39,'bold',mint,'mm')
 title(d,x,837,line,30,'med',white,'mm')
def compose(img,s):
 d=ImageDraw.Draw(img);t=s['t'];seg=s['seg'];a=s['theta'];x,y=s['p']
 if seg==0:
  common(d,1,'沿黑线走一圈',181)
  title(d,705,77,'俯视加速模拟',29,'reg',pale)
  arrow(d,1260,76,0.,.97)
  title(d,1295,76,'车头方向',31,'med',white)
  d.line((1490,77,1553,77),fill='#1bc298',width=11)
  title(d,1575,76,'已走路线',31,'med',white)
  sc=W/222.5
  cx,cy=960+x*sc,540-y*sc
  arrow(d,cx+111*cos(a),cy-111*sin(a),a,1.22)
  if t<4.75:caption(d,'从 A1 出发，沿黑线依次经过 18 个格子的中心')
  elif t<10.9:
   caption(d,'比如 A3 和 B3，虽然挨着，中间没有黑线就不能直走')
   if t>=5.6 and t<=10.7:
    tx,ty=round(960-15*sc),round(540-15*sc)
    for sgn in [1,-1]:
     d.line((tx-21,ty-21*sgn,tx+21,ty+21*sgn),fill='#fff4d6',width=15)
    for sgn in [1,-1]:
     d.line((tx-21,ty-21*sgn,tx+21,ty+21*sgn),fill='#c64c23',width=9)
  elif t<13.55:caption(d,'遇到拐角，先在黑方块中心转向，再向前走')
  elif t<15.9:caption(d,'最后从 C1 经过 B1，回到起点 A1')
  else:caption(d,'回到 A1，完成一圈')
 elif seg==1:
  common(d,2,'在 A6 原地右转',80)
  title(d,1830,76,'转弯回放    A5  →  A6  →  B6',34,'med',pale,'rm')
  d.line((1368,146,1368,932),fill='#41665c',width=2)
  dial(d,s)
  if t<19.84:caption(d,'先沿线进入 A6，让左右大轮的中点对准黑方块中心')
  elif t<22.45:caption(d,'左右大轮反向转，前后小轮随动，车头右转 90°')
  else:caption(d,'车头对准下一段黑线后，两只大轮向前滚动走到 B6')
 else:
  high=t<29.85
  common(d,3,'喜光，向亮处走' if high else '耐阴，掉头去阴凉处',82)
  title(d,1838,75,'A 排选位演示    /    模拟照度',32,'med',pale,'rm')
  title(d,83,157,'天竺葵    目标 11,000–20,000 lx' if high else '白掌    目标 800–2,200 lx',35,'med',yellow if high else mint)
  title(d,1838,157,'A3  →  A4  →  A5' if high else 'A5  →  A4  →  A3  →  A2  →  A1',33,'med',white,'rm')
  k=1920/196;X=960+k*x
  if X>365:d.line((224,350,X-137,350),fill='#709086',width=2)
  if X<1556:d.line((X+137,350,1695,350),fill='#709086',width=2)
  vals=[1400,2800,5000,8500,13000,17200]
  # numeric markers tucked against the upper edge of the corresponding six cells.
  for i,v in enumerate(vals):
   cx=round(960+k*P[i,0])
   if abs(cx-X)<167:continue
   clr=('#ffd393' if high else mint) if (i in ([4,5] if high else [0])) else '#e4eee5'
   title(d,cx,310,format(v,',')+' lx',32,'med',clr,'mm')
   d.ellipse((cx-6,344,cx+6,356),fill=clr)
  if t<26.94:txt='A3 只有 5,000 lx，低于喜光档的下限'
  elif t<28.72:txt='A4 还是偏暗，继续测下一格'
  elif t<29.85:txt='A5 测得 13,000 lx，合适，停车'
  elif t<32.4:txt='换成耐阴档，A5 太亮，花盆原地掉头 180°'
  elif t<36.08:txt='沿原来的黑线返回，每到一个格心就测一次光'
  else:txt='A1 测得 1,400 lx，适合耐阴档，停车'
  caption(d,txt,1022)
 return img
def render_set(frames):
 r=Renderer(W,H)
 for t in frames:
  s=story(t);im=compose(r.render(s),s);im.save('f%.1f.jpg'%t,quality=93,subsampling=0)
if __name__=='__main__':render_set([float(i) for i in sys.argv[1:]])
