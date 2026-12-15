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
  c=self.get_cairo_context(self.pixel_array)
  draw(c,min(self.clock.get_value(),getattr(self,"limit",ends[-1])))
  if not getattr(self,'fast',False):self.pixel_array[:,:,[0,2]]=self.pixel_array[:,:,[2,0]]
class Film(Scene):
 chapter=None
 def __init__(self,**kw):super().__init__(camera_class=FilmCamera,**kw)
 def construct(self):
  a,b=(0,ends[-1]) if self.chapter is None else cuts[self.chapter:self.chapter+2]
  self.camera.limit=b-1/config.frame_rate;self.camera.clock=ValueTracker(a);self.add(self.camera.clock)
  self.play(self.camera.clock.animate.set_value(b),rate_func=linear,run_time=b-a)
for idx in range(20):globals()['Chapter%d'%idx]=type('Chapter%d'%idx,(Film,),{'chapter':idx})
def export(idx):
 cam=FilmCamera(pixel_width=1920,pixel_height=1080);cam.fast=True;cam.clock=ValueTracker()
 a,b=cuts[idx:idx+2]
 with av.open('part%d.mp4'%idx,'w') as file:
  stream=file.add_stream('libx264',rate=30);stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p';stream.options={'preset':'superfast','crf':'16','threads':'3'}
  for frame in range(a*30,b*30):
   cam.clock.set_value(frame/30);cam.capture_mobjects([])
   pic=av.VideoFrame.from_ndarray(cam.pixel_array,format='bgra')
   for packet in stream.encode(pic):file.mux(packet)
  for packet in stream.encode():file.mux(packet)
 print('done',idx,flush=True)
def preview(times):
 im=Image.new('RGB',(1440,270*((len(times)+2)//3)))
 for i,v in enumerate(times):
  surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080);draw(cairo.Context(surf),v)
  img=Image.frombuffer('RGBA',(1920,1080),surf.get_data(),'raw','BGRA',0,1).resize((480,270))
  im.paste(img,(i%3*480,i//3*270))
 im.save('check.jpg',quality=94)
import json
from math import sin,cos,pi
data=json.loads(Path('timing.json').read_text(encoding='utf8'))
cuts=ends=data['cuts'];names=data['names']
subs=json.loads(Path('subs.json').read_text(encoding='utf8'));starts=[r[0] for r in subs]
M=mathtext
def at(*pairs):return next(v for a,v in reversed(pairs) if t>=a)
def ring(x,y,r,c=G,w=4):
 ink(c);ctx.set_line_width(w);ctx.arc(x,y,r,0,2*pi);ctx.stroke()
def arrow(p,q,c,w=8):
 x,y=q;u=math.atan2(y-p[1],x-p[0]);line(p,q,c,w)
 for a in [u-.48,u+.48]:line(q,(x-25*cos(a),y-25*sin(a)),c,w)
def tag(x,y,i,r=29):
 dot(x,y,r,[A,B,C,P][i]);txt(str(i),x,y,int(r*1.15),BG)
def seg(x,y,h,v=0,b=None):
 if b is None:b=1-v
 line((x-h,y),(x+h,y),G,6)
 for s in [-1,1]:ring(x+s*h,y,34)
 l=x+h*(2*v-1);r=x+h*(2*b-1)
 line((l,y),(r,y),D,5)
 for j in range(1,16):dot(mix(l,r,j/16),y,7,D)
 if abs(l-r)<3:dot(x,y,29,Y)
 else:
  dot(l,y,min(29,abs(l-r)*.46),A);dot(r,y,min(29,abs(l-r)*.46),B) if abs(l-r)<60 else tag(r,y,1)
  if abs(l-r)>=60:tag(l,y,0)
def notes(*ss,x=1400,y=295,g=137):
 for j,s in enumerate(ss):
  if not s:continue
  korean=any('가'<=k<='힣' for k in s)
  txt(s,x,y+j*g,43 if korean else 56,[W,H,Y,D][j%4],not korean,width=850)
def val(v):return ('%.2f'%(0 if abs(v)<.0001 else v)).replace('-','−')
def mat(x,y,L,label='T',gap=155):
 n=len(L);h=n*36+7;w=n*gap/2+6
 for d in [-1,1]:
  xx=x+d*w;line((xx,y-h),(xx,y+h),D,4)
  for e in [-1,1]:line((xx,y+e*h),(xx-d*16,y+e*h),D,4)
 M(label+' =',x-w-94,y,47)
 for i,row in enumerate(L):
  for j,a in enumerate(row):
   s=a if isinstance(a,str) else val(a)
   M(s,x+gap*(j-(n-1)/2),y+(i-(n-1)/2)*72,46,Y if s.startswith('−') and label=='T⁻¹' else [A,B,C][j],width=gap-8)
def prob(v):return [[1-v,v],[v,1-v]]
def opening():
 u=float(t>=5.5)-f(8,13)
 x=960-465*f(27,33);h=464-144*f(27,33)
 y=448
 if t<7 or t>=27:seg(x,y,h,u)
 else:
  seg(960,327,h,.5*f(7,12))
  if t>12:
   a=pi*f(12,20)
   for j in range(101):
    q=j*pi/100;dot(960+464*cos(q),647-118*sin(q),3,G)
   for j in range(101):dot(960+464*cos(j*pi/100),647+118*sin(j*pi/100),3,G)
   for j in range(2):tag(960+(-1)**j*(-464*cos(a)),647-(-1)**j*118*sin(a),j)
   txt('유한 고전  ·  합류',960,215,38,Y);txt('양자  ·  가역 경로',1670,640,38,H)
 txt(at((0,'두 가지 가능한 상태'),(4,'0  ↔  1'),(7,'정보를 그대로 보존하며 연속적으로 교환할 수 있을까?'),(20,'무엇이 가능한 변환을 결정할까?'),(29,'확률을 좌표로 나타내면?')),960,845,49)
def simplex():
 if t<69 or t>=86:
  u=f(36,40) if t<69 else 1-f(86,92)
  p=(495-320+550*u,448+274*u);q=(815-620*u,448-256*u);o=(195,722)
  if u:
   for k in range(6):
    line((195+k*106,722),(195+k*106,192),G,2,u);line((195,722-k*106),(725,722-k*106),G,2,u)
   M('p₀',803,722,47,A,u);M('p₁',116,208,47,B,u)
  line(p,q,D,6,1-u+u*f(49,52));tag(*p,0);tag(*q,1)
  if 37<=t<69:
   v=.3+.55*f(53,57)-.85*f(57,62)
   x=725-530*v;y=722-530*v
   line((x,722),(x,y),A,3);line((195,y),(x,y),B,3);arrow(o,(x,y),H);dot(x,y,12,H)
   notes('확률분포',f'p = ({val(1-v)}, {val(v)})','p₀, p₁ ≥ 0' if t>44 else '', 'p₀ + p₁ = 1' if t>46 else '')
   if t>62:ring(*p,40,Y);ring(*q,40,Y)
  txt(at((0,'측정 결과'),(49,'가능한 분포의 집합'),(53,'두 끝점의 확률적 혼합'),(62,'끝점은 순수 상태'),(86,'각 끝점은 어디로 이동할까?')),500,837,42)
 else:
  u=f(69,72);v=f(73,76);a=.48+1.1*f(74,84)
  pts=[(725,722),(195,192),(195,722)]
  xyz=[(-1,-.65,-.7),(0,1,0),(1,-.65,-.7),(0,-.65,1)]
  pts[2]=(195,192+530*u)
  pts.append(pts[2])
  for j,(x,y,z) in enumerate(xyz):
   pts[j]=(mix(pts[j][0],490+290*(x*cos(a)+z*sin(a)),v),mix(pts[j][1],463-265*y+110*(z*cos(a)-x*sin(a)),v))
  n=3+int(t>=73)
  for i,j in itertools.combinations(range(n),2):line(pts[i],pts[j],D,5)
  for j in range(n):tag(*pts[j],j)
  notes('삼각형' if n==3 else '사면체',f'{n}개의 결과  ·  {n-1}차원','Σ pᵢ = 1    pᵢ ≥ 0','단체의 꼭짓점 = 순수 상태' if t>=77 else '')
def classical():
 v=.25*f(93,97)+.25*f(118,121)-.5*f(122,124)+f(125,127)-f(128,130)+f(130,136)-f(138,141)+.5*f(141,151)-.5*f(152,153)+.5*f(153,156)
 if t>=174:v=.5-.5*f(174,175)+f(175,178)-.5*f(178,181)
 b=1-.4*f(97,101)-.1*f(118,121) if t<122 else 1-v
 seg(495,448,320,v,b)
 if t<118:
  if t>=93:
   M('0 → 1     '+val(v),495,300,47,A);M('1 → 0     '+val(1-b),495,605,47,B)
  if t>=101:mat(1460,405,[[1-v,1-b],[v,b]])
  if t>=104:txt('입력 0        입력 1',1460,255,32,D)
  if t>=109:notes('Tᵢⱼ ≥ 0      Σᵢ Tᵢⱼ = 1','확률행렬' if t>=114 else '',x=1410,y=620,g=121)
  return
 M('t = '+val(v) if t>=121 else 'a → t ← b',495,285,54,H)
 M('L / L₀ = '+val(abs(b-v)),495,604,49)
 mat(1460,302,[[1-v,1-b],[v,b]])
 if t<164:
  M('det T = '+val(b-v),1400,501,51,Y)
  if t<121:mat(1460,705,[['1−a','b'],['a','1−b']])
  elif t<151:mat(1460,705,[['1−t','t'],['t','1−t']])
  else:notes('모든 입력 → (0.5, 0.5)','차원   1 → 0' if t>=157 else '',y=642,g=116)
 else:
  notes('det T = (1−t)² − t²',at((164,''),(168,'= 1 − 2t + t² − t²'),(171,'= 1 − 2t'),(174,'det T = '+val(1-2*v))), '역행렬 없음' if t>=182 else '',y=493,g=127)
def path():
 x=165;y=482
 line((x,y),(900,y),D);line((x,185),(x,795),D)
 M('+1',110,257,38);M('−1',110,707,38);M('0',110,y,38)
 u=f(197,204)
 for j in range(401):
  s=j/400;d=1-2*s+.28*sin(2*pi*s)*f(187,191)
  dot(x+700*s,y-225*d,4,H if s<=u else G)
 for j in [0,1]:dot(x+700*j,y+225*(2*j-1),15,[A,B][j])
 if u>=.5:dot(515,y,18,Y);M('s*',515,545,43,Y)
 notes('임의의 연속 경로  T(s)','det I = 1     det X = −1' if t>=192 else 'I → X','중간값 정리' if t>=197 else '', 'det T(s*) = 0' if u>=.5 else '')
 txt('두 상태를 맞바꾸는 모든 연속 경로',521,844,36,D)
def inverse():
 v=.25*f(225,229)
 if t<225:
  seg(495,448,320,.2)
  notes('역변환의 두 조건','T⁻¹ T = I' if t>215 else '','T⁻¹도 확률행렬' if t>=221 else '')
  return
 mat(1450,275,prob(v));M('det T = '+val(1-2*v),1390,457,46)
 if t>=233:mat(1450,619,prob(-.5),'T⁻¹')
 if t>=243:txt('T와 그 역이 모두 확률행렬이려면?',1380,831,40,Y)
 for j in range(2):
  y=330+j*320
  if j and t<237:continue
  line((96,y),(900,y),G,4);line((308,y),(688,y),D,9)
  for k in [0,1]:M(str(k),308+k*380,y+71,36,D)
  h=190*(1-2*v)*(1+f(235,239)) if not j else 190*(1+f(239,242))
  line((498-h,y),(498+h,y),C if not j else Y,6)
  for k in [0,1]:tag(498+(2*k-1)*h,y,k)
  txt(('실제 출력 범위' if t<235 else '실제 출력 범위에 역행렬 적용') if not j else '전체 선분에 역행렬 적용',498,y-115,37)
 if t>=241:M('−0.5',118,722,39,Y);M('1.5',878,722,39,Y)
def paint(context,time):
 global ctx,t
 ctx=context;t=time;ctx.identity_matrix();ctx.scale(ctx.get_target().get_width()/1920,ctx.get_target().get_height()/1080)
 ink(BG);ctx.paint()
 i=min(19,bisect.bisect_right(cuts,t)-1)
 txt(f'{i+1:02}',116,78,34,H);line((172,55),(172,100),G)
 s=names[i];txt(s,210+glyph(s,36,W,False).get_width()/2,78,36)
 txt('고전 확률론과 양자역학',1608,78,30,D)
 line((90,139),(1830,139),G,2);line((90,139),(90+1740*t/560,139),H,4)
 if i==0:opening()
 elif i<=2:simplex()
 elif i<=6:classical()
 elif i==7:path()
 elif i<=9:inverse()
 elif i<=11:proof()
 elif i<=13:group()
 elif i==14:amp()
 elif i<=16 or (i==18 and t<507):compare()
 else:ball()
 line((100,902),(1820,902),G,2)
 txt(subs[bisect.bisect_right(starts,t*1000)-1][2],960,967,44,W,width=1740)





def draw(context,time):
 global t,ctx
 for boundary in [7,27,86,187,212,225,248,278,307,348,367,394,456,484,507]:
  if boundary<=time<boundary+.48:
   paint(context,boundary-1/30);context.push_group();paint(context,time);context.pop_group_to_source();context.paint_with_alpha(smooth((time-boundary)/.48));return
 paint(context,time)
def proof():
 if t<278:
  seg(491,301,316)
  ring(175,301,42,Y)
  M('e',175,222,42,A)
  u=f(249,253)
  line((175,640),(807,640),G,6)
  for x,s,c in [(175,'u',C),(807,'v',P)]:
   dot(x,640,18,c);M(s,x,703,42,c)
  p=(175+379*u,301+339*u)
  arrow((175,339),(554,603),D)
  dot(*p,17,Y,u);M('T e',740,560,45,Y,u)
  if t>=254:
   for x,c in [(175,C),(807,P)]:
    xx=mix(x,175,f(255,264));yy=640-339*f(255,264)
    ring(xx,yy,34,c)
   M('T⁻¹',245,507,46,H)
  notes('가정    0 < λ < 1    u ≠ v','Te = λu + (1−λ)v' if t>=251 else '',at((0,''),(254,'T⁻¹(λu + (1−λ)v)'),(257,'e = λT⁻¹u + (1−λ)T⁻¹v'),(265,'e = T⁻¹u = T⁻¹v')),at((0,''),(265,'순수 상태의 극점 조건'),(270,'u ≠ v   ⇒   T⁻¹u ≠ T⁻¹v'),(275,'모순   ·   혼합으로 보낼 수 없다')),y=253,g=160)
  M('λ = 0.4',491,817,40,D)
 else:
  perm=[1,2,0]
  for j,k in enumerate(perm):
   y=298+j*188;z=298+k*188
   tag(193,y,j);ring(788,y,35)
   u=f(278+j*2,281+j*2)
   line((244,y),(mix(244,737,u),mix(y,z,u)),[A,B,C][j],5)
   if u==1:tag(788,z,j)
  txt('입력',193,197,32,D);txt('출력',788,197,32,D)
  if t<288:notes('꼭짓점은 꼭짓점으로','T eⱼ = eₖ','서로 다른 열 → 서로 다른 행' if t>=283 else '')
  else:
   mat(1440,409,[[str(int(perm[j]==i)) if t>288+j*2 else '' for j in range(3)] for i in range(3)],'P',108)
   notes(at((0,'각 열에 하나의 1'),(295,'순열행렬'),(301,'P⁻¹ = Pᵀ')), 'P와 그 역은 모두 확률행렬' if t>=303 else '',y=624,g=126)
def group():
 if t<322 or t>=348:
  seg(495,448,320)
  if t<322:
   ring(175,448,44,Y);ring(815,448,44,Y)
   if t>=315:
    seg(1380,326,254);M('I',1380,222,44)
    if t>=318:seg(1380,649,254,1);M('X',1380,550,44)
  else:
   u=f(352,359);x=175+640*u
   ring(x,448,43,Y)
   txt('혼합 상태' if 0<u<1 else '순수 상태',x,343,36,Y)
   notes('분포 전체는 연속','(1−s, s)','순수 상태는 두 끝점뿐','순수성을 유지하는 경로는?' if t>=360 else '')
 else:
  for j,p in enumerate(itertools.permutations(range(3))):
   x=242+j%3*335;y=340+j//3*330
   pts=[(x,y-100),(x-103,y+71),(x+103,y+71)]
   if t<322+j*.94:continue
   if t>=335:ring(x,y,151,H if j==int((t-335)*.8)%6 and t<343 else G,3)
   for k in range(3):line(pts[k],pts[k-1],D,3)
   for k in range(3):tag(*pts[k],p[k])
  notes('3! = 6','n! = n(n−1) ⋯ 1' if t>=328 else '','순열군' if t>=332 else '','유한하고 이산적인 변환들' if t>=336 else '',x=1490)
  if t>=332:M('Sₙ',1670,569,50,Y)
def axes(x,y,r):
 for d,e in [(r,0),(0,r)]:line((x-d,y-e),(x+d,y+e),G,3)
def amp():
 x=496;y=476;r=264
 if t<388:
  seg(x,y,320)
  notes('두 측정 결과', 'ψ = (α, β)' if t>=372 else '', 'p₀ = |α|²     p₁ = |β|²' if t>=378 else '', 'p₀ + p₁ = 1' if t>=381 else '')
 else:
  axes(x,y,r);line((x+r,y),(x,y-r),D,4)
  for j in range(301):
   a=2*pi*j/300
   if j/300<=f(388,393):dot(x+r*cos(a),y-r*sin(a),3,H)
  for j in range(2):tag(x+r*(1-j),y-r*j,j)
  notes('확률의 선분','p₀ + p₁ = 1','실수 진폭의 단위원','α² + β² = 1')
def rotation(x,y,r,a,basis=0):
 ring(x,y,r,G,4);axes(x,y,r+15)
 for j,c in enumerate([A,B]):
  q=basis+j*pi/2
  if basis:
   line((x-r*cos(q),y+r*sin(q)),(x+r*cos(q),y-r*sin(q)),Y,4)
  q=a+j*pi/2
  arrow((x,y),(x+r*cos(q),y-r*sin(q)),c,9)
  dot(x+r*cos(q),y-r*sin(q),10,c)
 u,v=cos(a)*32,-sin(a)*32
 line((x+u,y+v),(x+u+v,y+v-u),W,3);line((x+v,y-u),(x+u+v,y+v-u),W,3)
def compare():
 a=pi/4*(f(395,405)+f(407,411)-2*f(417,420)+f(420,426)-f(434,438)+f(439,441))
 if t>=484:a=pi/4*(f(486,491)+f(501,506))
 b=pi/4*(f(441,443)-f(445,448)) if t<484 else 0
 v=sin(a)**2;d=cos(2*a);c=cos(a);s=sin(a)
 M('t = sin² θ = '+val(v),454,196,42,H)
 M('θ = %.1f°'%math.degrees(a),1390,196,42,H)
 txt('고전',147,196,32,D);txt('양자',1082,196,32,D)
 line((957,176),(957,739),G,2)
 seg(457,385,303,v)
 rotation(1210,404,158,a,b)
 mat(514,589,prob(v))
 ctx.save();ctx.translate(1630,393);ctx.scale(.81,.81);mat(0,0,[[c,-s],[s,c]],'U');ctx.restore()
 M('det T = '+val(d),458,731,40,Y)
 M('det U = 1       ‖u‖ = ‖v‖ = 1       u · v = 0',1395,618,36,H)
 txt('총변동 거리   %.3f     '%abs(d)+('역행렬 없음' if abs(d)<1e-8 else '순열 · 가역' if abs(d)>1-1e-14 else '확률 역변환 불가'),453,811,34,Y,width=833)
 txt('트레이스 거리   1.000      역회전 가능',1394,698,35,H)
 for x,w in [(457,v),(1390,sin(a-b)**2)]:
  if x==457:continue
  txt('회전한 기준' if b else '공통 확률 (%)',1103,810,29,D)
  for j,z in enumerate([w,1-w]):
   y=779+63*j
   txt('입력 '+str(j),1298,y,27,[A,B][j])
   rect(1369,y-13,220,26,B);rect(1369,y-13,220*(1-z),26,A)
   M('%d : %d'%(round(100*(1-z)),100-round(100*(1-z))),1710,y,34)
 if abs(d)<1e-8 and not b:txt('두 입력이 같은 분포로 합류',457,275,34,Y) if t<492 else None
 if 412<=t<417:M('−e₀ ∼ e₀',1627,533,37,Y)
 if 452<=t<456:M('U†U = I',1627,533,37,Y)
 if 492<=t<501:txt('가역 확률 변환은 I 또는 X',457,266,32,D)
def ball():
 x,y,r=501,507,292
 def project(u,v,w):
  return x+r*u,y+r*(.32*v-.9474*w)
 grad=cairo.RadialGradient(x-116,y-128,0,x,y,r)
 grad.add_color_stop_rgb(0,.18,.35,.46);grad.add_color_stop_rgb(1,.044,.101,.159)
 ctx.set_source(grad);ctx.arc(x,y,r,0,2*pi);ctx.fill();ring(x,y,r,D,3)
 for j in range(7):
  a=j*pi/7+.6*f(456,466)+.6*f(515,532)
  for k in range(141):
   q=2*pi*k/140
   dot(*project(sin(q)*cos(a),sin(q)*sin(a),cos(q)),1.9,H,.34 if sin(q)*sin(a)>0 else .1)
 for j in range(180):
  q=j*pi/90;dot(*project(cos(q),sin(q),0),2,D,.7)
 line(project(0,0,1),project(0,0,-1),Y,5)
 if 464<=t<478:
  dot(*project(0,0,.48-.96*f(465,470)),17,Y)
 a=pi*(f(478,483) if t<484 else 1-f(508,515)+f(540,554))
 for k in range(151):
  q=a*k/150;dot(*project(sin(q),0,cos(q)),3,H)
 for j in range(2):tag(*project((-1)**j*sin(a),0,(-1)**j*cos(a)),j)
 if t<484:
  notes('밀도행렬  →  블로흐 좌표','ρ = (I + r · σ) / 2',at((0,'실수 진폭의 각 θ  →  구에서 2θ'),(464,'표면  |r| = 1    ·    내부  |r| < 1'),(470,'고전 비트  ·  z축 위의 지름'),(478,'회전 내내  |r| = 1')), 'z = p₀ − p₁' if t>=470 else '')
 elif t<523:notes('유한 고전계','순열군  ·  이산적','큐비트','유니터리 변환  ·  연속 경로')
 elif t<540:
  notes('Lucien Hardy   ·   2001','다섯 공리', '공리 5    순수 상태 사이의 연속적 가역성' if t>=527 else '',at((0,''),(531,'유한 고전 확률론 배제'),(534,'이 조건만으로는 충분하지 않다')))
  txt('quant-ph/0101012   ·   Axiom 5',1395,832,30,D)
 else:
  notes('어떤 원리를 만족해야 하는가?','연속적인 가역 변환','그 원리를 허용하는 상태 공간', '두 순수 상태를 정보 손실 없이 교환' if t>=551 else '')
if __name__=='__main__':
 for i in map(int,sys.argv[1:] or range(20)):export(i)



