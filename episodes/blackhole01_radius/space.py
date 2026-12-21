"""Orthographic sphere ray casting and projected orbital grids."""
from prepare import here,work
import json,moderngl as gl, numpy as np, cairo
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFilter
from math import *
from episodes.complex_flow02.scene import c,path,D,ln,X,Y
def terrain():
 im=Image.new('L',(3072,1536))
 draw=ImageDraw.Draw(im)
 for item in json.loads((here/'land.geojson').read_text(encoding='utf8'))['features']:
  geo=item['geometry']
  for poly in geo['coordinates'] if geo['type']=='MultiPolygon' else [geo['coordinates']]:
   for i,ring in enumerate(poly):
    draw.polygon([((180+x)*3072/360,(90-y)*1536/180) for x,y in ring],fill=0 if i else 255)
 # Natural Earth land and a deterministic fractal noise field for clouds and solar granulation.
 rng=np.random.default_rng(145)
 a=rng.standard_normal((768,1536)).astype('f')
 b=np.zeros_like(a)
 for s in (.6,1.5,3,7,15,32,64):
  z=gaussian_filter(a,s,mode='wrap')
  b+=z/z.std()*s**.16
 noise=Image.fromarray(np.clip(127+b*24,0,255).astype('uint8')).resize(im.size)
 return Image.merge('RGB',(im,noise,im.filter(ImageFilter.GaussianBlur(6))))
ctx=gl.create_standalone_context()
tex=ctx.texture((3072,1536),3,terrain().tobytes())
tex.build_mipmaps();tex.use(0)
shader=ctx.program(vertex_shader="""#version 330
out vec2 xy;
void main(){
 vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 xy=(2.*p-1.)*1.25;
 gl_Position=vec4(2.*p-1.,0,1);
}""",fragment_shader="""#version 330
in vec2 xy;
out vec4 pix;
uniform sampler2D terrain;
uniform float yaw,pitch,t,px;
uniform int kind;
float f(vec2 p){return texture(terrain,p).g;}
void main(){
 float r=length(xy);
 float a=1.-smoothstep(1.-px,1.+px,r);
 float z=sqrt(max(0.,1.-r*r));
 vec3 n=vec3(xy.x,-xy.y,z);
 float lat=n.y*cos(pitch)+n.z*sin(pitch);
 float lon=atan(n.x,n.z*cos(pitch)-n.y*sin(pitch));
 vec2 uv=vec2(.5+(lon+yaw)/6.283185,.5-asin(clamp(lat,-1.,1.))/3.14159);
 float d=max(0.,dot(n,normalize(vec3(-.84,.57,.54))));
 float rim=pow(1.-z,3.);
 float h=max(r-1.,0.);
 vec3 col,glow;
 float alpha;
 if(kind==0){
  vec3 m=texture(terrain,uv).rgb;
  float moss=smoothstep(.28,.8,m.g+.27*cos(15.*uv.y));
  vec3 land=mix(vec3(.72,.55,.33),vec3(.10,.42,.30),moss)*(.65+.5*m.g);
  vec3 ocean=mix(vec3(.025,.13,.32),vec3(.06,.42,.61),m.g*.46+m.b*.85);
  col=mix(ocean,land,m.r);
  col=mix(col,vec3(.87,.94,.99),smoothstep(.81,.98,abs(lat)+.1*m.g));
  vec2 w=uv+vec2(.021*sin(uv.y*44.+f(uv)*4.)+t*.00065,.01*sin(uv.x*70.));
  float cloud=smoothstep(.47,.80,.65*f(w*1.16)+.35*f(w*3.6));
  col=mix(col,vec3(1.),cloud*.94);
  col*=.12+1.03*pow(d,.72);
  col+=vec3(.24,.58,.94)*(rim+.07)*(.34+.86*d);
  col+=vec3(.53,.73,.81)*pow(max(0.,dot(n,normalize(vec3(-.46,.35,.85)))),34.)*(1.-m.x)*.48;
  glow=vec3(.19,.55,.93);alpha=(.34+.65*d)*(.44*exp(-h*24.)+.53*exp(-h*89.));
 }else if(kind==1){
  float noise=f(uv*2.+.002*t)*.44+f(uv*6.)*.38+f(uv*17.)*.18;
  col=mix(vec3(.87,.19,.026),vec3(1.2,1.01,.48),smoothstep(.21,.78,noise))*(.93+.13*z);
  float arc=f(vec2(atan(xy.y,xy.x)*2.,h-.025*t));
  glow=vec3(1.,.42,.06);alpha=exp(-h*(12.+23.*arc))*(.5+arc);
 }else{
  col=vec3(.003,.009,.021);
  glow=vec3(.98,.68,.31);alpha=.78*exp(-h*67.)+.18*exp(-h*17.);
 }
 float v=clamp(alpha,0.,1.)*(1.-a);
 pix=vec4((col*a+glow*v).bgr,a+v);
}""")
vao=ctx.vertex_array(shader,[])
targets={}
def sphere(x,y,r,t,kind=0,yaw=None,pitch=.36):
 if r<2:return
 n=ceil(r*2.5/64)*64
 if n not in targets:targets[n]=ctx.simple_framebuffer((n,n),components=4)
 fb=targets[n];fb.use();tex.use()
 for k,v in dict(yaw=1.57+.11*t if yaw is None else yaw,pitch=pitch,t=t,px=1.25/n,kind=kind).items():shader[k].value=v
 vao.render(vertices=3)
 ar=bytearray(fb.read(components=4))
 surf=cairo.ImageSurface.create_for_data(ar,cairo.FORMAT_ARGB32,n,n)
 c.save();c.translate(x-1.25*r,y-1.25*r);c.scale(2.5*r/n,2.5*r/n);c.set_source_surface(surf,0,0);c.paint();c.restore()
def ring(x,y,r,tilt,rot,front,col=X,a=.55,width=2):
 theta=np.linspace(0,pi,100)+(0 if front else pi)
 xx=r*np.cos(theta);yy=r*np.sin(theta)*sin(tilt)
 path(list(zip(x+xx*cos(rot)-yy*sin(rot),y+xx*sin(rot)+yy*cos(rot))),col,width,a)
def halo(x,y,r,t,kind=0):
 for front in (False,True):
  if front:sphere(x,y,r,t,kind,pitch=.31+.17*sin(t*.41))
  for j in range(3):
   ring(x,y,r*(1.25+.20*j),.39+.17*cos(.4*t),-.24+.17*sin(.48*t),front,'ffc167' if kind else X,.4-j*.086,2.4)

