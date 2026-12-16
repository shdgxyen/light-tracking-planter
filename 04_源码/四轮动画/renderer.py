from model import *
from story import *
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
from pathlib import Path
from functools import lru_cache
@lru_cache(1)
def chinese_font():
 for root in (Path('/System/Library/Fonts'),Path('/Library/Fonts'),Path.home()/'Library/Fonts'):
  found=next(root.rglob('PingFang.ttc'),None)
  if found:return str(found)
 for root in Path('/System/Library/AssetsV2').glob('com_apple_MobileAsset_Font*'):
  found=next(root.glob('*/AssetData/PingFang.ttc'),None)
  if found:return str(found)
 raise FileNotFoundError('未找到 macOS 字体 PingFang.ttc，请在字体册中启用苹方。')

@lru_cache(128)
def font(size,style='reg'):
 if style=='num':return ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf',size)
 return ImageFont.truetype(chinese_font(),size,index={'reg':3,'med':7,'bold':11}[style])
def print_board(c):
 # texture in R ink strength, G normalized distance along path, B pigment for labels and cell lines.
 k=24
 w,h=180*k,90*k
 im=Image.new("RGB",(w,h))
 d=ImageDraw.Draw(im)
 def xy(p):return (int((p[0]+90)*k),int((45-p[1])*k))
 for i in range(7):d.line((30*i*k,0,30*i*k,h),(0,0,90),3)
 for i in range(4):d.line((0,30*i*k,w,30*i*k),(0,0,90),3)
 for idx,p in enumerate(P):
  q=P[(idx+1)%18]
  for u in range(120):
   d.line((xy(p+(q-p)*u/120),xy(p+(q-p)*(u+1)/120)),(255,round((idx+u/120)*14),0),round(1.55*k))
 for idx,p in enumerate(P):
  d.rectangle([xy(p+[-3.5,3.5]),xy(p+[3.5,-3.5])],(255,idx*14,0))
  d.text(xy(p+[-13.1,13.3]),L[idx],font=font(round(3.6*k),'num'),fill=(0,0,242),anchor='lt')
 d.rectangle((11.5*k,29.4*k,18.5*k,30.6*k),(255,245,0))
 tex=c.texture((w,h),3,im.tobytes())
 tex.repeat_x=False;tex.repeat_y=False;tex.build_mipmaps()
 tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
 return tex
vs='''#version 330
uniform mat4 mvp,model;
in vec3 pos,norm,col;out vec3 wPos,N,albedo,local;
void main(){vec4 x=model*vec4(pos,1.0);wPos=x.xyz;N=mat3(model)*norm;albedo=col;local=pos;gl_Position=mvp*x;}
'''
fs='''#version 330
in vec3 wPos,N,albedo,local;
out vec4 outColor;
uniform sampler2D board,depthTex;
uniform mat4 sunView;
uniform vec3 eye,sun;
uniform vec2 car;
uniform float trail;
uniform int layer,scene;
float hash12(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float shadow(vec3 n,float softness){
 vec3 uv=(sunView*vec4(wPos+.032*n,1.)).xyz*.5+.5;
 if(max(abs(uv.x-.5),abs(uv.y-.5))>.49)return 0.;
 float total=0.;
 for(int i=0;i<24;i++){
 float f=float(i)+.5;
 vec2 off=vec2(cos(f*2.39996),sin(f*2.39996))*sqrt(f/24.)*softness;
 float dz=uv.z-texture(depthTex,uv.xy+off).r;
 total+=smoothstep(.00014,.00027,dz);
 }
 return total/24.;
}
void main(){
 vec3 p=wPos,n=normalize(N);
 vec2 rel=p.xy-car;
 vec3 c=albedo;
 float grain=hash12(gl_FragCoord.xy)-.5;
 float de=length(rel);
 float lside=smoothstep(-87.,82.,p.x);
 float stripe=p.x+0.37*p.y-0.4*p.z;
 float win=(smoothstep(0.,20.,stripe)-smoothstep(36.,47.,stripe)+smoothstep(46.,57.,stripe)-smoothstep(89.,100.,stripe));
 if(layer==0){
   vec2 D=abs(p.xy+vec2(1.,.6))-vec2(90,45);
   float dist=length(max(D,vec2(0.)));
   float sh=1.-.48*exp(-dist*.34)-.22*exp(-dist*.085);
   vec3 felt=mix(vec3(.067,.16,.16),vec3(.156,.292,.259),smoothstep(-112.,99.,stripe));
   felt*=1.+win*.067+.046*grain;
   outColor=vec4(felt*sh,1.);return;
 }
 if(layer==1 && p.z>-.005){
    vec2 uv=vec2(p.x/180.+.5,.5-p.y/90.);
    vec3 ink=texture(board,uv).rgb;
    vec3 cool=vec3(.796,.864,.86),warm=vec3(1.,.951,.83);
    if(scene==2){cool=vec3(.59,.73,.78);warm=vec3(1.,.899,.653);}
    c=mix(cool,warm,lside)+win*vec3(.022,.015,.01);
    c=mix(c,vec3(.23,.305,.292),ink.b);
    vec3 track=vec3(.074,.107,.11);
    float id=ink.g*255./(14.*max(.02,ink.r));
    float pass=step(id,trail);
    if(scene==1)pass*=step(3.92,id);
    if(scene>=2)pass=0.;
    track=mix(track,vec3(.019,.599,.49),pass);
    c=mix(c,track,ink.r);
    float sh=0.;
    if(de<48.)sh=shadow(n,.012);
    c*=1.-.36*sh;
    c*=1.-.37*exp(-.024*max(0.,de-7.)*max(0.,de-7.))-.16*exp(-.008*de*de);
    c+=grain*.009;
    outColor=vec4(c,1.);return;
 }
 if(dot(n,eye)<-.001)n=-n;
 if(scene==4) {
   float ambient=.74+.13*abs(n.z)+.069*dot(n,vec3(.866,-.5,0.));
   float sh=shadow(n,.0022);
   vec3 outc=c*(ambient+.34*max(0.,dot(n,sun))*(1.-sh));
   float edge=pow(1.-abs(dot(n,eye)),3.);
   outColor=vec4(outc+vec3(.044*edge+grain*.005),1.);
   return;
 }
 float gloss=.046;
 float key=clamp(dot(n,sun),0.,1.);
 float shade=layer==1?0.:shadow(n,.0025);
 float ambient=.675+.17*n.z+.068*dot(n,vec3(-1.,-.5,0.));
 if(layer==3){ambient+=.025;gloss=.068;key=.72*key+.28*abs(dot(n,sun));}
 float spec=pow(max(0.,dot(normalize(sun+eye),n)),32.);
 float edge=pow(1.-abs(dot(n,eye)),3.);
 float occl=1.;
 if(layer==2){
   if(p.z<1.8)occl=.56+.23*p.z;
   if(p.z>7.5 && p.z<9.1)occl*=.63+.37*smoothstep(6.,10.,de);
   if(p.z>9.1&&p.z<18.85&&de<6.6)occl*=.74+.26*smoothstep(9.2,11.4,p.z);
   if(p.z>10.5&&p.z<18.9&&de<6.4)c+=.025*(hash12(local.xy*3.+vec2(0.,local.z))-.5);
 }
 if(layer==4 || layer==6)occl=.5+.5*smoothstep(.0,2.5,p.z);
 vec3 light=vec3(ambient)*vec3(.968,.989,1.)+(1.-shade)*key*.435*vec3(1.08,.987,.86);
 c*=light*occl;
 c+=spec*gloss*(1.-shade)+edge*.042+.007*grain;
 outColor=vec4(c,1.);
}
'''
shadowvs='''#version 330
in vec3 pos;uniform mat4 mvp,model;
void main(){gl_Position=mvp*model*vec4(pos,1.);}
'''
def upload(prog,name,m):
 prog[name].write(np.ascontiguousarray(m.T,dtype='f4').tobytes())
class Renderer:
 def __init__(self,W,H):
  c=self.c=gl.create_standalone_context(require=330)
  self.W=W;self.H=H
  self.prog=p=c.program(vertex_shader=vs,fragment_shader=fs)
  self.sh=sh=c.program(vertex_shader=shadowvs,fragment_shader='#version 330\nvoid main(){}')
  self.verts=[];self.sc=[]
  for a in build():
   b=c.buffer(a)
   self.verts.append(c.vertex_array(p,[(b,'3f 3f 3f','pos','norm','col')]))
   self.sc.append(c.vertex_array(sh,[(b,'3f 24x','pos')]))
  self.tex=print_board(c)
  self.dep=dep=c.depth_texture((1536,1536))
  dep.compare_func='';dep.repeat_x=dep.repeat_y=False
  self.shad=c.framebuffer(depth_attachment=dep)
  self.fb=c.framebuffer([c.renderbuffer((W,H),components=4,samples=4)],c.depth_renderbuffer((W,H),samples=4))
  self.res=c.simple_framebuffer((W,H),components=4)
  c.enable(gl.DEPTH_TEST);c.disable(gl.CULL_FACE)
  p['depthTex']=1;p['board']=0
 def render(self,s):
  c=self.c; p=self.prog;sh=self.sh
  x,y=s['p'];a=s['theta'];M=transform((x,y,0),rot(a));seg=s['seg']
  transforms=[(0,np.eye(4)),(1,np.eye(4)),(2,M),(3,M),(7,M)]
  for u in [-1,1]:
   angle=(s['dist']-u*a*9.75)/3.
   transforms.append((4,M@transform((0,u*9.75,3.),rot(angle,1))))
  for side,(yaw,rad) in swivel.pose(s).items():
   B=M@transform((side*swivel.PIVOT,0,0),rot(yaw))
   transforms.append((5,B))
   transforms.append((6,B@transform((-swivel.TRAIL,0,swivel.R),rot(rad,1))))
  if seg==4:
   transforms=[item for item in transforms if item[0] in (2,4,5,6)]
   sunview,light=view((x,y,3.),45.,140.,-55.,1.)
  else:sunview,light=view((x,y,12.),65.,128.,54.,1.)
  self.shad.use();self.shad.clear(depth=1.);upload(sh,'mvp',sunview)
  for i,m in (transforms if seg==4 else transforms[2:]):
   upload(sh,'model',m);self.sc[i].render()
  self.fb.use();self.fb.clear(.11,.19,.16,1.)
  if seg==1:vp=(int(self.W*.713),int(self.H*.73))
  else:vp=(self.W,self.H)
  if seg==1:c.viewport=(0,int(self.H*.137),*vp)
  if seg==4:
   self.fb.clear(.084,.176,.168,1.)
   camMat,eye=view(*((0.,0.,3.8),s['zoom'],s['az'],s['el']),vp[0]/vp[1])
  elif seg==3:
   camMat,eye=view(*((x,y,17.2),s['zoom'],s['az'],s['el']),vp[0]/vp[1])
  else:camMat,eye=view(*cam(s),vp[0]/vp[1])
  upload(p,'mvp',camMat);upload(p,'sunView',sunview)
  p['eye'].value=tuple(eye);p['sun'].value=tuple(light)
  p['car'].value=(x,y);p['trail']=s['trail'];p['scene']=seg
  self.dep.use(1);self.tex.use(0)
  for i,m in transforms:
   p['layer']=i;upload(p,'model',m);self.verts[i].render()
  c.viewport=(0,0,self.W,self.H)
  c.copy_framebuffer(self.res,self.fb)
  raw=self.res.read(components=3,alignment=1)
  return Image.frombytes('RGB',(self.W,self.H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if __name__=='__main__':
 import time
 r=Renderer(1920,1080);print(r.c.info['GL_RENDERER'])
 for t in (0.,6.8,17.3,20.8,22.4,24.7,25.5,29.,36.8):
  start=time.time()
  im=r.render(story(t));print(t,time.time()-start,flush=True);im.save('raw%.1f.png'%t)
