from manim import Scene,Camera,ValueTracker,linear,config
from PIL import Image,ImageDraw,ImageFont
import cairo, numpy as np, av, sys,os,math,itertools,bisect
from pathlib import Path
from functools import lru_cache
os.chdir(Path(__file__).parent)
BG='#091119'; W='#eff4ff'; D='#96aabe'; G='#304154'; A='#549fff'; B='#ff9c52'; C='#5de6ae'; P='#ad90ff'; Y='#ffdb70'; H='#64ddfa'
def clamp(x):return max(0,min(1,x))
def smooth(x):
 x=clamp(x);return x*x*(3-2*x)
def f(a,b):return smooth((t-a)/(b-a))
def mix(a,b,q):return a+(b-a)*q
@lru_cache(None)
def rgb(c):return tuple(int(c[k:k+2],16)/255 for k in (1,3,5))
def ink(c,o=1):ctx.set_source_rgba(*rgb(c),clamp(o))
def line(p,q,c=D,w=3,o=1):
 ink(c,o);ctx.set_line_width(w);ctx.move_to(*p);ctx.line_to(*q);ctx.stroke()
def rect(x,y,w,h,c,o=1):
 ink(c,o);ctx.rectangle(x,y,w,h);ctx.fill()
def dot(x,y,r,c,o=1):
 ink(c,o);ctx.arc(x,y,r,0,6.284);ctx.fill()
@lru_cache(1024)
def glyph(s,z,c,m):
 font=ImageFont.truetype('cambria.ttc' if m else 'malgunbd.ttf',z,index=int(m))
 if m and 'ᐟ' in s:
  i=s.index('ᐟ')
  base=glyph(s[:i-1],z,c,m);power=glyph(s[i-1:i+2].replace('ᐟ','/').translate(str.maketrans('¹²³','123')),int(z*.61),c,m)
  tail=glyph(s[i+2:],z,c,m)
  g=cairo.ImageSurface(cairo.FORMAT_ARGB32,base.get_width()+power.get_width()+tail.get_width(),base.get_height()+14)
  tmp=cairo.Context(g)
  for src,x,y in [(base,0,14),(power,base.get_width()-3,0),(tail,base.get_width()+power.get_width(),14)]:
   tmp.set_source_surface(src,x,y);tmp.paint()
  return g
 a,b,d,e=font.getbbox(s)
 im=Image.new('RGBA',(d-a+6,e-b+6));ImageDraw.Draw(im).text((3-a,3-b),s,font=font,fill=c)
 return cairo.ImageSurface.create_for_data(bytearray(im.convert('RGBa').tobytes('raw','BGRa')),cairo.FORMAT_ARGB32,*im.size)
def txt(s,x,y,z=44,c=W,m=False,o=1,width=1750):
 if o<=0:return
 g=glyph(str(s),z,c,m);w,h=g.get_width(),g.get_height()
 ctx.save();ctx.translate(x,y);r=min(1,width/w);ctx.scale(r,r);ctx.set_source_surface(g,-w/2,-h/2);ctx.paint_with_alpha(clamp(o));ctx.restore()
def mathtext(s,x,y,z=58,c=W,o=1,width=1600):txt(s,x,y,z,c,True,o,width)
class FilmCamera(Camera):
 def capture_mobjects(self,mobjects,**kw):
  # Cairo ARGB32 on Windows is BGRA. Fast export uses native ordering.
  surface=cairo.ImageSurface.create_for_data(self.pixel_array,cairo.FORMAT_ARGB32,self.pixel_width,self.pixel_height)
  c=cairo.Context(surface);c.scale(self.pixel_width/1920,self.pixel_height/1080)
  draw(c,min(self.clock.get_value(),getattr(self,"limit",ends[-1])))
  if not getattr(self,'fast',False):self.pixel_array[:,:,[0,2]]=self.pixel_array[:,:,[2,0]]
class Film(Scene):
 chapter=None
 def __init__(self,**kw):super().__init__(camera_class=FilmCamera,**kw)
 def construct(self):
  a,b=(0,ends[-1]) if self.chapter is None else cuts[self.chapter:self.chapter+2]
  self.camera.limit=b-1/config.frame_rate;self.camera.clock=ValueTracker(a);self.add(self.camera.clock)
  self.play(self.camera.clock.animate.set_value(b),rate_func=linear,run_time=b-a)
for idx in range(21):globals()['Chapter%d'%idx]=type('Chapter%d'%idx,(Film,),{'chapter':idx})
def export(idx):
 cam=FilmCamera(pixel_width=1920,pixel_height=1080);cam.fast=True;cam.clock=ValueTracker()
 a,b=cuts[idx:idx+2]
 with av.open('scenes/%02d/video.mp4'%idx,'w') as file:
  stream=file.add_stream('libx264',rate=30);stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p';stream.options={'preset':'superfast','crf':'16','threads':'3'}
  for frame in range(round(a*30),round(b*30)):
   cam.clock.set_value(frame/30);cam.capture_mobjects([])
   pic=av.VideoFrame(1920,1080,'bgra');pic.planes[0].update(cam.pixel_array)
   for packet in stream.encode(pic):file.mux(packet)
  for packet in stream.encode():file.mux(packet)
 print('done',idx,flush=True)
def preview(times):
 im=Image.new('RGB',(1440,270*((len(times)+2)//3)))
 for i,v in enumerate(times):
  surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080);draw(cairo.Context(surf),v)
  img=Image.frombuffer('RGBA',(1920,1080),surf.get_data(),'raw','BGRA',0,1).resize((480,270))
  im.paste(img,(i%3*480,i//3*270))

 im.save("check.jpg",quality=94)
import json
from math import sin,cos,pi,sqrt
data=json.loads(Path('timing.json').read_text(encoding='utf8'))
cuts=ends=data['cuts'];subs=data['subs'];starts=[a for a,b,c in subs]
M=mathtext
def ring(x,y,r,c=D,w=3):
 ink(c);ctx.set_line_width(w);ctx.arc(x,y,r,0,2*pi);ctx.stroke()
def arrow(p,q,c,w=7):
 x,y=q;a=math.atan2(y-p[1],x-p[0]);line(p,q,c,w)
 if math.dist(p,q)>25:
  for b in (a-.46,a+.46):line(q,(x-22*cos(b),y-22*sin(b)),c,w)
def pick(d):return d[max(k for k in d if k<=n)]
def stage(k,l=0,h=.8):return smooth((n-k+u-l)/(h-l))
def sphere(x,y,r):
 grad=cairo.RadialGradient(x-r*.4,y-r*.4,0,x,y,r)
 grad.add_color_stop_rgb(0,.14,.29,.38);grad.add_color_stop_rgb(1,.045,.095,.15)
 ctx.set_source(grad);ctx.arc(x,y,r,0,2*pi);ctx.fill();ring(x,y,r,D)
 for j in range(-2,3):
  ctx.save();ctx.translate(x,y);ctx.scale(.08+.4*abs(j),1);ring(0,0,r,G,2);ctx.restore()
 for j in range(-2,3):
  ctx.save();ctx.translate(x,y+j*r*.36);ctx.scale(1,.17);ring(0,0,r*sqrt(1-(j*.36)**2),G,3);ctx.restore()
 line((x-r-20,y),(x+r+20,y),D,2);line((x,y-r-20),(x,y+r+20),D,2)
 M('X',x+r+49,y,33,D);M('Z',x,y-r-43,33,D)
def bar(x,y,p,w=540,l='0',r='1'):
 rect(x-w/2,y-7,w,14,B);rect(x-w/2,y-7,w*p,14,H)
 for a,v,z,c in [(-1,p,l,H),(1,1-p,r,B)]:M(f'{z}    {100*v:.0f}%',x+a*w*.33,y+54,39,c)
def mat(x,y,vals,mode='all',w=135,size=60,progress=1):
 if progress<=0:return
 if isinstance(vals,str):vals=vals.split()
 for s in (-1,1):
  h=x+s*(w+15);line((h,y-116),(h,y+116),D,5)
  for j in (-1,1):line((h,y+j*116),(h-19*s,y+j*116),D,5)
 for i,v in enumerate(vals):
  a=x+(i%2-.5)*w;b=y+(i//2-.5)*106
  d=i in (0,3);c=H if d else Y
  active=mode=='all' or mode==('diag' if d else 'cross') or mode==i
  op=smooth(progress*5-i)
  if active:rect(a-w*.46,b-47,w*.92,94,c,.11*op)
  M(v,a,b,size,c if active else D,op,w*.88)
def formula(s,y=770,x=960,z=61,c=Y,w=1610):
 M(s,x,y+12*(1-smooth(u*5)),z,c,.55+.45*smooth(u*5),w)
def devices():
 ang=pi/2*stage(11)
 for j,x in enumerate([505,1415]):
  col=[H,Y][j];y=463
  txt(['장치 A','장치 B'][j]+('   ·   '+['동전으로 선택','플러스 상태'][j] if n>=8+j else ''),x,211,39,col)
  if 7<=n<=9:
   if j==0 and n>=8:
    v=abs(cos((t-starts[7])*3))
    ctx.save();ctx.translate(x,y);ctx.scale(.08+.92*v,1);dot(0,0,87,Y);ring(0,0,77,B);ctx.restore()
    if v>.45:M('0' if cos((t-starts[7])*3)>0 else '1',x,y,74,BG)
    formula('P(0) = P(1) = ½',692,x,48,H)
   elif j and n>=9:
    for s in (-1,1):M('|0⟩' if s<0 else '|1⟩',x+s*180*(1-stage(9)),y,60,H,1-stage(9))
    M('|+⟩ = (|0⟩ + |1⟩) / √2',x,y,53,Y,stage(9))
   else:ring(x,y,107,G);M('?',x,y,80,D)
   continue
  ring(x,y,143,G);dot(x,y,12,col)
  for k in range(4):
   v=((t*.58+k/4)%1);dot(x-330+v*313,y,9,col,sin(pi*v))
  if n>=2:
   a=ang;dx,dy=sin(a),-cos(a)
   arrow((x-155*dx,y-155*dy),(x+155*dx,y+155*dy),col)
   M('X' if a>.79 else 'Z',x+191*dx,y+191*dy,39,col)
  if n>=3:
   if n!=11 or ang>=pi/2:bar(x,680,(.5+.5*j*sin(ang)),510,*(['+','−'] if ang>.79 else ['0','1']))
  if n in (5,6):txt(['최소 순도','최대 순도'][j],x,828,37,col)
  if n>=13:M(['P(+) = ½','P(+) = 1'][j],x,834,45,col)
def deriv():
 if n<=22:
  x,y=471,592;a=.76;b=.76+.69*cos(t*.8)
  def pt(a,r):return x+r*cos(a),y-r*sin(a)
  for k in (0,pi/2):arrow(pt(k,-70),pt(k,407),D,3)
  arrow((x,y),pt(a,335),H);M('|+⟩',*pt(a,410),48,H)
  if n>=20:
   q=pt(b,335*cos(a-b));line(pt(b,-170),pt(b,355),Y,3);line(pt(a,335),q,D,3);arrow((x,y),q,Y,6);dot(*q,9,Y)
  M('|+⟩ = (|0⟩ + |1⟩) / √2',1340,278,52,H)
  formula(pick({18:'|ψ⟩ = |+⟩',19:'α = β = 1 / √2',20:'P(φ) = |⟨φ|ψ⟩|²',21:'⟨φ|ψ⟩ ⟨φ|ψ⟩*',22:'⟨φ|ψ⟩ ⟨ψ|φ⟩'}),491,1340,61)
  if n>=20:bar(1340,690,cos(a-b)**2,565,'φ','φ⊥')
 elif n<=29:
  v=stage(23);M('⟨φ|',960-208-94*v,252,70,D);M('|φ⟩',960+208+94*v,252,70,D)
  M('|ψ⟩⟨ψ|',960,252,70,H);line((820,322),(820+280*v,322),Y,5)
  if n<=26:
   v=stage(25)
   for i,z in enumerate(['α','β']):
    M(z,747,490+96*i,59,H,1-v)
    M(z+'*',1024+151*i,535,59,H,1-v)
   for center,width,height in [(747,53,92),(1100,139,52)]:
    for direction in (-1,1):
     xx=center+direction*width
     line((xx,534-height),(xx,534+height),D,4,1-v)
     for side in (-1,1):line((xx,534+side*height),(xx-15*direction,534+side*height),D,4,1-v)
   M('×',882,534,49,D,1-v)
   for i in range(4):
    q=smooth(5*v-i)
    if 0<q<1:
     x=1010+(i%2-.5)*217;y=534+(i//2-.5)*106
     M(['α','β'][i//2],mix(747,x-23,q),mix(490+96*(i//2),y,q),43,H,1-q)
     M(['α*','β*'][i%2],mix(1024+151*(i%2),x+23,q),mix(535,y,q),43,Y,1-q)
  M('ρ  =',540,534,74,H,stage(24))
  mat(1010,534,['|α|²','αβ*','βα*','|β|²'] if n<27 else ['½']*4,pick({23:'all',28:'diag',29:'cross'}),217,58,stage(25) if n<27 else stage(27))
  formula(pick({23:'P(φ) = ⟨φ| ( |ψ⟩⟨ψ| ) |φ⟩',25:'ρ = |ψ⟩⟨ψ|',26:'P(φ) = ⟨φ| ρ |φ⟩',27:'α = β = 1 / √2',28:'P(0) = |α|²      P(1) = |β|²',29:'ρ₀₁ = αβ*      ρ₁₀ = βα*'}),794)
 elif n<=36:
  for j in (0,1):
   x=960;y=305+246*j
   s=str(j);line((340,425),(670,y),G,4);line((1230,y),(1570,425),G,4)
   v=(t*.45+j*.5)%1;dot(340+330*v,425+(y-425)*v,10,[H,Y][j])
   M(['p','1 − p'][j]+'    |'+s+'⟩',530,y+(-35 if not j else 35),41,[H,Y][j])
   M(('P(φ | '+s+')' if n<34 else '⟨φ| ρ'+['₀','₁'][j]+' |φ⟩'),x,y,59,[H,Y][j])
  M('φ',1630,425,56,W)
  formula(pick({30:'P(φ) = ?',32:'0   →   φ               1   →   φ',33:'P(φ) = p P(φ | 0) + (1 − p) P(φ | 1)',34:'p ⟨φ|ρ₀|φ⟩ + (1 − p) ⟨φ|ρ₁|φ⟩',35:'⟨φ| [ pρ₀ + (1 − p)ρ₁ ] |φ⟩',36:'ρ = Σᵢ pᵢ ρᵢ       Σᵢ pᵢ = 1'}))
 else:
  for j,x in enumerate([496,1424]):
   txt((['0 상태','1 상태'] if n==37 else ['확률적 혼합','플러스 상태'])[j],x,225,40,[H,Y][j])
   vals=['1 0 0 0','0 0 0 1'][j] if n==37 else ['½ 0 0 ½','½ ½ ½ ½'][j]
   mat(x,448,vals,'cross' if 39<=n<=42 else min(3,int(u*5)) if n==43 else 'all',157)
   if n in (38,39,40,41,44,45):
    for i in range(4):
     if n==41 and i in (0,3):continue
     k=smooth(5*u-i)
     xx=x+(i%2-.5)*157;yy=448+(i//2-.5)*106+38
     line((xx-45,yy),(xx-45+90*k,yy),H if i in (0,3) else Y,4)
   if n>=43:M(['½ (½ + 0 + 0 + ½)','½ (½ + ½ + ½ + ½)'][j],x,651,45,W)
   if n>=45:bar(x,765,.5+.5*j,520,'+','−')
  if n<45:formula(pick({37:'ρ = ½ ρ₀ + ½ ρ₁',39:'½ ρ₀ + ½ ρ₁                 |+⟩⟨+|',42:'P(+) = ⟨+| ρ |+⟩',43:'P(+) = ½ (ρ₀₀ + ρ₀₁ + ρ₁₀ + ρ₁₁)'}),796)
def draw(c,v):
 global ctx,n,t,u
 ctx=c;t=v;n=bisect.bisect_right(starts,t);a,b,s=subs[n-1];u=clamp((t-a)/(b-a));j=bisect.bisect_right(cuts,t)-1
 rect(0,0,1920,1080,BG)
 txt(data['names'][j],960,82,43,W)
 line((110,151),(1810,151),G,2);line((110,151),(110+1700*t/cuts[-1],151),H,4)
 if n<=17:devices()
 elif n<=46:deriv()
 elif n<=75:purity()
 else:geometry()
 rect(0,898,1920,182,'#050c13')
 lines=[s]
 if len(s)>46:
  k=min((i for i,z in enumerate(s) if z==' '),key=lambda i:abs(i-len(s)/2))
  lines=[s[:k],s[k+1:]]
 for i,z in enumerate(lines):txt(z,960,984+(i-(len(lines)-1)/2)*58,41,W,width=1740)
def check(ids):
 preview([starts[i-1]+.7*(subs[i-1][1]-starts[i-1]) for i in ids])

def graph(p,k=1):
 x,y=1020,720
 for i in range(3):
  l=y-i*195;line((x,l),(x+696,l),G,2);M(['½','¾','1'][i],x-53,l,36,D)
  M(['0','½','1'][i],x+i*348,y+48,37,D)
 M('p',1795,y,44,H)
 def point(v):return x+696*v,y-390*(2*v-1)**2
 for i in range(int(200*k)):line(point(i/200),point((i+1)/200),Y,5)
 a,b=point(p);line((a,y),(a,b),H,3);dot(a,b,12,H)
 M(f'P = {p*p+(1-p)**2:.3f}',1368,243,50,Y)
def purity():
 if n<=56:
  a=.68+stage(48)*.37+(n>=51)*(t-starts[50])*.59
  for j,x in enumerate((486,1434)):
   y=482;col=[Y,H][j];txt(['하나의 상태벡터','동전으로 만든 상태'][j],x,217,39,col)
   ring(x,y,178,G);dx,dy=cos(a),-sin(a);line((x-188*dx,y-188*dy),(x+188*dx,y+188*dy),D,3)
   arrow((x,y),(x+174*dx*(1-.5*j),y+174*dy*(1-.5*j)),col)
   dot(x,y,6,W)
   M(['⟨ψ|ψ⟩ = 1','ρ = ½ I'][j],x,729,53,col)
   if n>=49+j*2:M(['P(ψ) = 1','⟨φ| ρ |φ⟩ = ½'][j],x,812,46,W)
  if n>=55:
   for j,x in enumerate((486,1434)):txt(['순수 상태','혼합 상태'][j],x,265,29,W)
 elif n<=59:
  k=stage(58);a=pi*k/2
  mat(477,483,['½','0','0','½'],'cross')
  mat(1430,483,[f'{z:.2f}' for z in ((1+sin(a))/2,cos(a)/2,cos(a)/2,(1-sin(a))/2)],'cross',175)
  txt('최대 혼합 상태',477,250,41,H);txt('플러스 상태',1430,250,41,Y)
  formula(f'Z   →   X       θ = {90*k:.0f}°',764)
 elif n<=63:
  M('ρ² = |ψ⟩⟨ψ| · |ψ⟩⟨ψ|',960,285,72,W)
  q=stage(62);M('|ψ⟩',960-246+141*q,490,76,H);M('⟨ψ|',960+246-141*q,490,76,H)
  M('⟨ψ|ψ⟩',960,490,71,Y,1-q);M('1',960,490,71,Y,q)
  line((828+102*q,561),(1092-102*q,561),Y,5)
  M('ρ² = ρ',960,733,87,H,stage(62))
  if n==63:txt('멱등성',960,837,36,Y)
 elif n<=69:
  for j,x in enumerate((497,1423)):
   txt(['순수 상태','최대 혼합 상태'][j],x,219,42,[Y,H][j])
   M('ρ²' if n!=67 else 'ρ',x-298,441,65,D)
   mat(x,441,'½ ½ ½ ½' if not j else ('½ 0 0 ½' if n==67 or n==64 and u<.42 else '¼ 0 0 ¼'),'diag',160)
   if n>=65:
    for h in (-1,1):
     v=stage(66);dot(x+h*80,441+h*53+v*(214-h*53),7,H,1-v)
    M('½ + ½ = 1' if not j or n==67 else '¼ + ¼ = ½',x,653,58,H,stage(66))
  formula('Tr(ρ) = 1' if n==67 else 'P = Tr(ρ²)',808)
 else:
  p=.5+.5*sin((t-starts[69])*.74) if n<=72 else stage(73) if n==73 else 1-stage(74,0,.55)+.5*stage(74,.55,1)
  mat(484,428,[f'{p:.2f}','0','0',f'{1-p:.2f}'],'diag',176)
  bar(484,644,p)
  if n>=73:graph(p,stage(73))
  else:formula('p          1 − p' if n<72 else 'p² + (1 − p)²',460,1350)
  formula('P = p² + (1 − p)²' if n>=72 else 'ρ = p ρ₀ + (1 − p) ρ₁',835,960,49)
def geometry():
 if n<=80:
  for i,(k,val) in enumerate(zip('XYZ',[.6,-.2,.4])):
   y=311+i*201;v=val*stage(77)
   if i==2 and n==79:v=.4*(1-stage(79,0,.35))+.75*(stage(79,.35,.68)-stage(79,.68,1))
   M(k,175,y,55,[H,Y,C][i]);bar(566,y,(1+v)/2,540,'+1','−1')
   M(f'{v:+.1f}' if n>=77 else '?',971,y,46,W)
  x,y=1430,550
  for dx,dy in [(320,0),(-162,140),(0,-293)]:arrow((x,y),(x+dx,y+dy),D,3)
  if n>=80:
   v=stage(80);arrow((x,y),(x+224*v,y-145*v),H);M('r = (0.6, −0.2, 0.4)',1440,807,45,H)
  else:M('0.7 − 0.3 = 0.4' if n==78 else '⟨σ⟩ = p₊ − p₋',1430,813,47,Y)
 elif n<=91:
  v=['(1 + z)/2','(x − iy)/2','(x + iy)/2','(1 − z)/2']
  if n<84:v[1:3]=['a − ib','a + ib'] if n<83 else ['x/2 − ib','x/2 + ib']
  mat(518,483,v,pick({81:'all',82:'diag',83:'cross',85:'all',87:'diag',88:'cross',89:'all'}),309,53)
  M('ρ',516,254,65,H)
  if n<=84:
   diagonal=n<=82
   for i in ([0,3] if diagonal else [1,2]):
    x=518+(i%2-.5)*309;y=483+(i//2-.5)*106
    k=smooth(2*u-(i//2))
    line((x-110,y+39),(x-110+220*k,y+39),H if diagonal else Y,5)
   M(pick({81:'(x, y, z)  →  ρ',82:'p₀ = (1 + z)/2       p₁ = (1 − z)/2',83:'ρ₀₁ + ρ₁₀ = 2a',84:'ρ₀₁ − ρ₁₀ = −2ib'}),960,788,52,Y,stage(n,.24,.85))
  if 85<=n<=89:
   for i in range(4):
    x=518+(i%2-.5)*309;y=483+(i//2-.5)*106
    if n==87 and i in (1,2) or n==88 and i in (0,3):continue
    line((x-103,y+38),(x-103+206*smooth(u*2),y+38),Y if i in (1,2) else H,4)
  formula(pick({81:'r = (x, y, z)',82:'p₀ + p₁ = 1',83:'x = ρ₀₁ + ρ₁₀',84:'y = i (ρ₀₁ − ρ₁₀)',85:'P = Tr(ρ²)',86:'ρ₀₀² + ρ₁₁² + 2ρ₀₁ρ₁₀',87:'[(1 + z)² + (1 − z)²] / 4',88:'2 (x − iy)(x + iy) / 4',89:'P = (1 + x² + y² + z²) / 2',90:'|r|² = x² + y² + z²'}),373,1347,54,W,790)
  M(pick({81:'ρ = ρ†',82:'p₀ − p₁ = z',83:'a = x / 2',84:'b = y / 2',85:'ρ₀₁ = ρ₁₀*',86:'Tr(ρ²)',87:'(1 + z²) / 2',88:'(x² + y²) / 2',89:'P = (1 + |r|²) / 2'}),1347,573,59,Y,stage(n),786)
  M('½ ≤ P ≤ 1',960,785,63,H,stage(91))
 elif n<=98:
  x,y,r=511,536,282;sphere(x,y,r)
  a=.9+(t-starts[96])*1.2 if n>=97 else .9
  v=.68+.32*stage(94)-stage(95)+stage(96)-.32*stage(97,0,.18)
  if n==98:
   v=.68+.32*sin(u*2*pi)
   for k in [.28,.48,.68,.88]:ring(x,y,r*k,G,3)
  if n>=97:
   dot(x,y,r*v,H,.06);ring(x,y,r*v,Y,3)
   ctx.save();ctx.translate(x,y);ctx.scale(1,.26);ring(0,0,r*v,H,6);ctx.restore()
  q=x+r*v*sin(a),y-r*v*cos(a)
  arrow((x,y),q,H);dot(*q,10,Y)
  M('P = (1 + |r|²) / 2',1360,271,58,W)
  M(f'|r| = {v:.2f}',1360,411,61,H);M(f'P = {(1+v*v)/2:.3f}',1360,525,67,Y)
  axis=a*stage(93)*(1-stage(96))
  dx,dy=sin(axis),-cos(axis)
  line((x-r*dx,y-r*dy),(x+r*dx,y+r*dy),C,2)
  proj=r*v*cos(a-axis)
  q2=x+dx*proj,y+dy*proj
  line(q,q2,D,2);ring(*q2,12,C,4)
  bar(1360,683,(1+v*cos(a-axis))/2,610,'+','−')
  txt('측정축에 투영한 두 결과의 확률' if axis>.001 else 'Z축 측정',1360,813,32,D)
 elif n<=105:
  x,y,r=458,518,252;sphere(x,y,r)
  p=.5*(1-stage(100))+stage(102) if n<103 else .5+.5*cos((t-starts[102])*.54)
  line((x,y-r),(x,y+r),H,5);dot(x,y+r*(1-2*p),16,Y)
  graph(p);M(f'z = 2p − 1 = {2*p-1:.2f}',x,843,42,H)
  if n>=103:M('½ [1 + (2p − 1)²] = p² + (1 − p)²',1364,842,41,Y)
 elif n<=119:chord()
 else:ending()

def chord():
 x,y,r=465,520,274;sphere(x,y,r)
 k=stage(112);a=stage(106)*pi/2+max(0,t-starts[113])*.54
 dx,dy=sin(a),-cos(a);h=.36*k;v=-.29*k
 b=h*dx+v*dy;d=sqrt(1-h*h-v*v+b*b)
 def loc(s):return x+r*(h+dx*s),y+r*(v+dy*s)
 l,m=loc(-b-d),loc(-b+d);p=(d+b)/(2*d)
 if n==111:p=.5+.39*sin(2*pi*u)
 if n>=114:
  for i in range(min(15,int((t-starts[113])/.58))):
   aa=pi/2+i*.3132;xx,yy=sin(aa),-cos(aa);bb=h*xx+v*yy;dd=sqrt(1-h*h-v*v+bb*bb)
   def end(s):return x+r*(h+xx*s),y+r*(v+yy*s)
   line(end(-bb-dd),end(-bb+dd),D,2,.32)
 line(l,m,W,4);dot(*l,14,B);dot(*m,14,H)
 q=(mix(l[0],m[0],p),mix(l[1],m[1],p));dot(*q,15,Y);ring(*q,23,Y,2)
 if n<110:
  for j,xx in enumerate([1120,1585]):
   M(['|+⟩','|−⟩'][j],xx,261,51,[H,B][j])
   mat(xx,461,'½ ½ ½ ½' if not j else '½ −½ −½ ½','cross',138,49)
  M('½ ρ₊ + ½ ρ₋ = ½ I',1350,719,56,Y,stage(107))
  if n>=108:
   for sign in (-1,1):
    w=stage(108,0 if sign<0 else .4,.45 if sign<0 else .85)
    for xx in [1120,1585]:
     x0=xx+sign*69;y0=461-sign*53+35
     line((x0-48,y0),(x0-48+96*w,y0),Y,4)
  if n>=108:M('½ (½) + ½ (−½) = 0',1350,818,44,D)
 else:
  M('ρ = p ρ₁ + (1 − p) ρ₂',1345,292,55,W)
  bar(1345,463,p,650,'ρ₁','ρ₂')
  M(f'r = ({(q[0]-x)/r:.2f},  0,  {(y-q[1])/r:.2f})',1345,658,52,Y)
  txt('같은 점을 만드는 서로 다른 조합' if n>=114 else '두 상태의 가중평균',1345,781,37,D)
def ending():
 a=pi*.5*(stage(124,0,.42)-stage(125,0,.88))
 for j,x in enumerate([501,1419]):
  y=489;r=209;col=[H,Y][j];sphere(x,y,r)
  txt(['장치 A   ·   최대 혼합 상태','장치 B   ·   플러스 상태'][j],x,192,35,col)
  if j:arrow((x,y),(x+r,y),Y,8)
  if n<=123:
   M(['ρ = ½ I','ρ = |+⟩⟨+|'][j],x-333,377,38,col,stage(121,j*.42,.41+j*.42))
   if n>=122:
    for k in range(12):
     y0=y-15*k
     line((x+j*r,y0),(x+j*r,y0-7),D,2,stage(122))
    M('z = 0',x+80,615,38,C,stage(122))
  dot(x+r*j,y,13,col)
  dx,dy=sin(a),-cos(a)
  if n>=122:
   line((x-r*dx,y-r*dy),(x+r*dx,y+r*dy),C,4)
   q=x+j*r*dx*dx,y+j*r*dx*dy
   if j:
    for i in range(18):line((mix(x+r,q[0],i/18),mix(y,q[1],i/18)),(mix(x+r,q[0],(i+.45)/18),mix(y,q[1],(i+.45)/18)),W,3)
   ring(*q,16,C,4)
  if n<127:bar(x,756,(1+j*dx)/2,539,*(['+','−'] if a>.6 else ['0','1']))
  else:M(['|r| = 0       P = ½','|r| = 1       P = 1'][j],x,797,56,col)
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):export(i)



