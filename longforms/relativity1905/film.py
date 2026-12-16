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
for idx in range(16):globals()['Chapter%d'%idx]=type('Chapter%d'%idx,(Film,),{'chapter':idx})
def export(idx):
 cam=FilmCamera(pixel_width=1920,pixel_height=1080);cam.fast=True;cam.clock=ValueTracker()
 a,b=cuts[idx:idx+2]
 with av.open('part%d.mp4'%idx,'w') as file:
  stream=file.add_stream('libx264',rate=30);stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p';stream.options={'preset':'superfast','crf':'16','threads':'3'}
  for frame in range(round(a*30),round(b*30)):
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
rows=data["rows"]; starts=[r[0] for r in rows]
M=mathtext
def at(*pairs):return next(v for a,v in reversed(pairs) if t>=a)
def ring(x,y,r,c=G,w=4):
 ink(c);ctx.set_line_width(w);ctx.arc(x,y,r,0,2*pi);ctx.stroke()
def arrow(p,q,c,w=8):
 x,y=q;u=math.atan2(y-p[1],x-p[0]);line(p,q,c,w)
 for a in [u-.48,u+.48]:line(q,(x-25*cos(a),y-25*sin(a)),c,w)
def step(i):return clamp((t-rows[i-1][0])/(rows[i-1][1]-rows[i-1][0]))
def go(i):return smooth(step(i)*1.35)
def show(*pairs):return next(s for i,s in reversed(pairs) if n>=i)
def clock(x,y,r,u,c=H):
 dot(x,y,r,BG);ring(x,y,r,c,4)
 for i in range(12):
  a=i*pi/6;line((x+.85*r*cos(a),y+.85*r*sin(a)),(x+.96*r*cos(a),y+.96*r*sin(a)),D)
 a=u*pi/6;line((x,y),(x+.72*r*sin(a),y-.72*r*cos(a)),c,7);dot(x,y,8,W)
def paper():
 x=460
 for i in range(4,0,-1):rect(167+i*8,154+i*6,590,646,G)
 rect(167,154,590,646,'#ebe5d6')
 M('Annalen der Physik',x,220,38,BG);line((214,263),(708,263),BG)
 M('Zur Elektrodynamik',x,360,49,BG);M('bewegter Körper.',x,425,49,BG)
 M('A. Einstein',x,517,37,BG)
 for i in range(7):rect(235,595+i*17,455 if i!=6 else 302,4,'#918d80')
 M('891',x,755,27,BG)
 txt('논문 표제 재구성',x,850,26,D)
 if n in [1,2,88,89,90]:
  if n==2:
   for j in range(2):
    y=335+j*270;clock(1100,y,82,step(2)*(6-j*1.2),[H,C][j]);rect(1240,y-8,480-j*96,16,[H,C][j])
   txt('시간 간격     ·     길이     ·     동시성',1360,785,40,Y)
  else:
   M('1905',1320,320,116,Y);txt('특수 상대성 이론' if n!=89 else '움직이는 물체의 전기역학에 관하여',1320,485,54,W,width=940)
   txt('공간과 시간' if n==88 else '전자기학   →   공간과 시간' if n==90 else '제17권     891–921쪽',1320,613,36,H)
  return
 txt('본문  31쪽',1320,204,38,D)
 for i in range(31):rect(890+28*i,270,19,78,H if i<31*go(3) else G)
 txt('정식 문헌 인용     0건',1320,431,57,Y,o=go(3))
 if n<7:
  txt(show((3,''),(4,'기존의 지식은 어디에 있을까?'),(5,'어떻게 이론을 전개했을까?'),(6,'기존 지식   →   전제   →   유도')),1320,623,44,C,o=go(n))
 else:
  for i,s in enumerate(['서론      맥스웰의 전자기학','§ 6        맥스웰–헤르츠 방정식','§ 9        로런츠의 전자기학']):
   txt(s,1320,544+i*83,38,C,o=smooth(step(85)*4-i) if n<=85 else 1)
  txt(show((83,''),(86,'개별 문헌의 서지정보 없음'),(87,'생략 동기는 원문만으로 확정할 수 없음')),1320,815,30,D)
def magnet():
 if n==11:
  x,y=685,538
  for i in range(9):arrow((118+i*70,260),(165+i*70,260),D,4)
  dot(x,y,138,A);ring(x,y,138,H)
  for a in [-.8,0,.8]:
   ctx.save();ctx.translate(x,y);ctx.scale(cos(a),1);ring(0,0,136,H,2);ctx.restore()
  arrow((x,y),(x+365,y),Y);txt('지구',x,y+193,39)
  txt('에테르에 대한 운동?',1410,408,51,Y);txt('절대운동 검출 실패',1410,576,44,H,o=go(11));return
 for j in range(2):
  y=322+330*j;q=step(8) if n<=8 else (t-starts[8 if n<75 else 74])%6/6
  a=300+305*q*(1-j);b=1050-305*q*j
  for k in range(2):
   rect(a+138*k,y-57,138,114,[A,B][k]);M('SN'[k],a+69+138*k,y,47)
  for r in [75,120,168]:
   ctx.save();ctx.translate(a+144,y);ctx.scale(2,.68);ring(0,0,r,G,2);ctx.restore()
  ctx.save();ctx.translate(b,y);ctx.scale(.36,1);ring(0,0,123,Y,13);ctx.restore()
  if n>=8:
   dot(b+44*cos(-q*12),y+123*sin(-q*12),12,C)
   arrow((a if not j else b,y-158),(a+224 if not j else b-224,y-158),H,6)
  txt(['자석 이동','도체 이동'][j],1460,y-63,44,H)
  txt(['변화하는 자기장과 전기장','움직이는 전하에 작용하는 자기력'][j] if n>=9 else '유도 전류',1460,y+28,34,W,width=645)
 txt('같은 상대 운동    ·    같은 유도 전류' if n<75 else '하나의 전자기 법칙    ·    두 관성계',960,848,39,C,o=go(8))
def principles():
 for j,s in enumerate(['고전 역학','맥스웰 전자기학','실험적 관찰']):
  y=290+j*182;txt(s,345,y,45,D);line((587,y),(840,472),G,5)
 dot(840,472,12,Y)
 for j,s in enumerate(['상대성 원리','광속 불변 원리']):
  y=323+300*j;arrow((840,472),(1080,y),Y,4)
  txt(s if n>=13+j else '?',1435,y-46,51,Y)
  if n>=13+j:
   txt(['모든 관성계에서 같은 물리 법칙','진공에서 측정한 빛의 속력  c'][j],1435,y+45,36,W,o=go(13+j))
 if n==14:
  for k in [-1,1]:dot(1435+k*300*step(14),779,11,Y)
 txt(show((12,''),(16,'두 원리의 물리적 배경'),(17,'서론    ·    이론과 관찰을 전제로 사용'),(18,'수학에서도    기본 정의   →   정리   →   새로운 정리'),(19,'문헌 인용  0건    ≠    배경지식  0개'),(20,'두 원리에서 어디까지 도달할 수 있을까?')),960,839,41,C,o=go(n))
def light():
 if n<=22:
  clock(1360,338,135,7);M('07 : 00',1360,548,52,Y)
  line((90,745),(1820,745),D,6);x=230+825*go(22)
  rect(x-450,522,555,172,A);rect(x+105,585,84,109,H)
  for i in range(5):rect(x-420+108*i,546,77,54,BG)
  for i in range(3):dot(x-320+200*i,711,34,G);dot(x-320+200*i,711,13,W)
  txt('기차의 도착    =    시계가 7시를 가리키는 순간',960,842,44,H,o=go(22));return
 if n<=26:
  u=step(24)*.75 if n<25 else min(2,.75+step(25)*2.5) if n==25 else 2
  for j,x in enumerate([412,1508]):
   clock(x,427,134,u if not j else 1 if n>=25 else 0,[H,C][j]);M('AB'[j],x,219,55)
  line((412,620),(1508,620),G,4)
  if n>=24:
   line((412,620),(412+1096*min(u,1),620),Y,6);dot(412+1096*(1-abs(1-u)),620,16,Y)
   if u>1:arrow((1508,636),(1508-1096*(u-1),636),C,5)
  M(show((23,'t A     ?     t B'),(24,'0 s   →   B'),(25,'( 0 s + 2 s ) / 2  =  1 s'),(26,'t B  =  ( t₁ + t₂ ) / 2')),960,778,62,Y);return
 for j in range(2):
  y=308+j*338;u=step(27) if n==27 else step(28) if n==28 else min(1,step(29)*1.18) if n==29 else 1
  if j and n<29:continue
  v=.6*j;L=500*(1-v*v);x=360+1000*v*u;z=360+1000*min(u,1+v-u)
  txt(['막대 기준','외부 기준'][j],188,y,35,[C,H][j])
  rect(x,y-7,L,14,D);line((360,y+84),(360+min(u,(1+v)/2)*1000,y+84),Y,6)
  if u>(1+v)/2:arrow((360+500*(1+v),y+115),(z,y+115),C,5)
  for k in [0,1]:clock(x+k*L,y,56,u*8-v*4*k if not j else u*8-2.4*k,H if j else C)
  dot(z,y+84 if u<=(1+v)/2 else y+115,13,W)
  txt(['같은 거리','앞쪽은 멀어지고 뒤쪽은 가까워짐'][j],1605,y-70,31,D,width=435)
  M(['1 s   +   1 s','2 s   +   0.5 s'][j],1550,y+38,52,Y,o=go(30))
 txt(show((27,'예시     v = 0.6c'),(31,'외부에서 같은 시각에 읽으면 앞 시계가 0.6초 뒤처진다'),(32,'동시성의 상대성'),(33,'빛의 속력   ×   이동 시간   =   이동 거리'),(34,'동기화의 정의   +   광속 불변   →   동시성의 상대성')),960,851,37,C)
@lru_cache(None)
def wrap(s):
 words=s.split();N=1 if len(s)<43 else 2 if len(s)<87 else 3
 lines=[]
 for k in range(N-1):
  j=min(range(1,len(words)),key=lambda j:abs(len(' '.join(words[:j]))-len(' '.join(words))/(N-k))-(2 if words[j-1].endswith(',') else 0))
  lines.append(' '.join(words[:j]));words=words[j:]
 return lines+[' '.join(words)]
def draw(context,time):
 global ctx,t,n
 ctx=context;ctx.identity_matrix();ctx.scale(ctx.get_target().get_width()/1920,ctx.get_target().get_height()/1080)
 def paint(v):
  global t,n
  t=v;n=bisect.bisect_right(starts,t)
  ink(BG);ctx.paint()
  j=bisect.bisect_right(cuts,t)-1
  txt(f'{j+1:02}',112,76,35,Y);txt(names[j],420,76,37,W,width=480)
  M('A. Einstein     /     1905',1610,76,33,D)
  line((78,128),(1842,128),G,2);line((78,128),(78+1764*t/ends[-1],128),Y,3)
  if n<=6 or 83<=n<=90:paper()
  elif n<=11 or 75<=n<=77:magnet()
  elif n<=20:principles()
  elif n<=34:light()
  elif n<=53:transform()
  elif n<=68:effects()
  elif n<=82:fields()
  else:finale()
 k=bisect.bisect_right(starts,time)
 if k in (2,3,7,11,12,21,23,27,35,41,46,54,59,62,64,69,74,75,78,83,88,91,95,100) and time-starts[k-1]<.42:
  paint(starts[k-1]-.001);ctx.push_group();paint(time);ctx.pop_group_to_source();ctx.paint_with_alpha(smooth((time-starts[k-1])/.42))
 else:paint(time)
 line((80,889),(1840,889),G,2)
 lines=wrap(rows[n-1][2])
 for i,s in enumerate(lines):txt(s,960,971+49*(i-(len(lines)-1)/2),40,W,width=1750)
def test(ids):
 preview([starts[i-1]+(rows[i-1][1]-starts[i-1])*.7 for i in ids])
def axes(q):
 x,y=545,748;ctx.save();ctx.rectangle(75,152,1020,714);ctx.clip()
 for i in range(-4,5):
  line((x+100*i,y),(x+100*i+240*q,y-400),G,2)
  if i>=0:line((x-400,y-100*i+240*q),(x+400,y-100*i-240*q),G,2)
 arrow((120,y),(986,y),D,4);arrow((x,y),(x,173),D,4)
 M('ct',472,191,38,D);M('x',1012,751,41,D)
 for k in [-1,1]:
  line((x,y),(x+410*k,y-410),Y,5);dot(x+k*410*step(n),y-410*step(n),12,Y)
 arrow((x,y),(x+300*(1 if n in (91,92) else q),y-500),C,6);arrow((x,y),(x+421,y-253*q),H,6)
 M('ct′',x+300*(1 if n in (91,92) else q)+47,228,40,C);M('x′',955,y-253*q-51,40,H)
 ctx.restore()
def eq(a,b,c='',d=''):
 for i,(s,col) in enumerate(zip([a,b,c,d],[D,H,C,Y])):
  if s:txt(s,1420,255+166*i,40 if i==0 else 54,col,not any('가'<=v<='힣' for v in s),width=790)
def transform():
 if n<=40:
  u=step(n) if n<=36 else .2+.8*step(n) if n in [37,39] else 1
  for j in range(2):
   y=363+281*j;x=145+440*j*u
   arrow((100,y),(1010,y),D,4)
   for k in range(10):line((x+92*k,y-12),(x+92*k,y+12),G,3) if x+92*k<990 else None
   dot(x,y,12,C);M(['O','O′'][j],x,y+57,39,C)
   arrow((x,y-74),(145+760*u,y-74),[Y,H][j],5);dot(145+760*u,y-74,14,Y)
   M(['x','x′'][j],(x+145+760*u)/2,y-128,46)
  line((145+760*u,305),(145+760*u,640),Y,2)
  eq(show((35,'같은 사건, 다른 좌표'),(38,'갈릴레이 변환'),(40,'광속 불변과 충돌')), 'x′ = x − vt' if n>=37 else '(x, t)   →   (x′, t′)', 't′ = t' if n>=37 else 't′ = ?', 'x′ / t′ = c − v ≠ c' if n>=39 else '')
 elif n<=45:
  axes(go(44))
  if n==41:eq('공통 원점에서 출발','x′ = x − vt','t′ = ?')
  if n==42:eq('균질성   →   선형 변환','x′ = A (x − vt)','t′ = B t + D x')
  if n==43:eq('양방향의 빛','x = ± ct   →   x′ = ± ct′','A (c − v) = c (B + cD)','A (c + v) = c (B − cD)' if step(43)>.38 else '')
  if n==44:eq('두 식을 더하고 빼면','B = A','D = −Av / c²','t′ = A (t − vx / c²)')
  if n==45:eq('방향 대칭과 역변환','A (v) = A (−v)','A² (1 − v² / c²) = 1','A = γ = 1 / √(1 − v² / c²)' if step(45)>.42 else '')
 else:
  txt('로런츠 변환',960,226,58,Y)
  M('x′ = γ (x − vt)',960,359,69,H);M('t′ = γ (t − vx / c²)',960,479,69,C)
  for j in range(2):
   x=489+942*j
   if n<47+2*j:continue
   arrow((x,661),(x+(1-2*j)*263,548),D,4)
   txt(['로런츠    ·    움직이는 물체의 전자기학','아인슈타인    ·    두 원리와 대칭성'][j],x,720,39,[D,Y][j],o=go(47+2*j))
  txt(show((46,''),(50,'다른 출발점에서 같은 변환 관계로'),(51,'역사적 영향과 논문 안의 유도는 별개의 문제'),(52,'§ 3     원리와 조건에서 직접 유도'),(53,'§ 4–5     이 변환에서 무엇이 따라올까?')),960,837,36,C)
def branch():
 txt('로런츠 변환',960,221,56,Y)
 for j,x in enumerate([377,960,1543]):
  arrow((960,295),(x,443),D,4)
  txt(['같은 시계','같은 시각','변화량의 비'][j],x,516,41,W)
  M(['Δx′ = 0','Δt = 0','Δx′ / Δt′'][j],x,626,57,H)
  txt(['시간 지연','길이 수축','속도 합성'][j],x,769,49,C,o=smooth(step(n)*5-j) if n in (64,95) else 1)
def effects():
 if n<=58:
  u=go(55) if n<=55 else step(57) if n==57 else 1
  for j in range(2):
   y=323+j*334;txt(['시계와 함께','외부에서'][j],263,y-118,36,D)
   line((156,y+88),(986,y+88),G,4);clock(326+515*u*j,y,87,4*u,H)
   M(['1.00 s','1.25 s'][j] if u==1 else 'Δt′' if j==0 else 'Δt',542,y+157,38,Y)
  eq('예시    v = 0.6c', 'Δt = γ (Δt′ + vΔx′ / c²)', 'Δx′ = 0' if n>=56 else '', 'Δt = γ Δt′' if n>=57 else '')
 elif n<=61:
  for j in range(2):
   x=164+172*j*go(59);y=358+287*j;L=753*(1-.2*j*go(60))
   rect(x,y,L,19,[D,H][j])
   for k in [x,x+L]:line((k,y-32),(k,y+51),Y,5)
   txt(['정지한 막대    10 m','외부에서 동시에 측정'][j],x+L/2,y-99,38,W)
   if j and n>=60:M('8 m',x+L/2,y+107,48,C,o=go(60))
  eq('예시    v = 0.6c','Δx′ = γ (Δx − vΔt)','Δt = 0','L = L₀ / γ' if n>=60 else '')
 elif n<=63:
  for j in range(2):
   y=375+265*j;line((140,y),(1030,y),G,5);x=140+610*[1.4,1.4/1.48][j]*go(62)
   arrow((140,y),(x,y),[D,C][j]);txt(['고전적 합    1.4c','상대론적 합    0.946c'][j],470,y-85,40)
  line((750,200),(750,803),Y,3);M('c',750,172,42,Y)
  eq('같은 방향의 두 속도','u = Δx / Δt','u = (u′ + v) / (1 + u′v / c²)','u′ = 0.8c,    v = 0.6c')
 else:
  branch()
  txt(show((64,''),(65,'하나의 식에 서로 다른 조건을 적용'),(66,'정리의 결론이 다음 정리의 전제가 된다'),(67,'§ 3   →   § 4   →   § 5'),(68,'§ 6에서도 이 변환만으로 충분할까?')),960,849,31,D)
def fields():
 if n<=73:
  txt('맥스웰–헤르츠 방정식',501,245,46,D)
  if n<72:txt('§ 6   전자기학' if n<71 else '기존의 물리 법칙을 전제로 사용',1390,469,44,Y,o=go(n))
  M('∇ × E = −∂B / ∂t',501,411,57,H);M('∇ × B = (1 / c²) ∂E / ∂t',501,552,53,C)
  txt('전하와 전류가 없는 진공   ·   현대 SI 표기',501,716,31,D)
  if n>=72:
   arrow((875,486),(1088,486),Y,5);txt('좌표 변환',983,406,31,Y)
   eq('움직이는 관성계','∇′ × E′ = −∂B′ / ∂t′','∇′ × B′ = (1 / c²) ∂E′ / ∂t′','E′, B′' if n>=73 else '')
 elif n in (74,96):
  for k,x in enumerate([487,1433]):
   txt(['정지계    ·    자기장만 존재','이동계    ·    전기장도 존재'][k],x,224,42,W)
   for i in range(-2,3):
    for j in range(3):
     a=x+132*i;b=370+123*j;ring(a,b,22+6*k,H);dot(a,b,6,H)
     if k:arrow((a+50,b-39),(a+50,b-39+85*go(n)),Y,5)
   M(['E = 0,    B ≠ 0','E′ = γ (v × B)'][k],x,756,53,[H,Y][k])
  txt('오른쪽으로 운동    ·    자기장은 화면 밖을 향함',960,845,33,D)
 else:
  txt('전자기학',409,292,48,D);txt('로런츠 변환',409,649,48,C)
  for y in [292,649]:line((624,y),(889,475),Y,5)
  dot(889,475,13,Y)
  for j,s in enumerate(['§ 7     진동수와 빛의 방향','§ 8     빛의 에너지와 복사압','§ 9     로런츠의 전자기학','§ 10   전자의 운동']):
   y=235+j*159;arrow((889,475),(1150,y),G,4);txt(s,1480,y,38,Y if n==79 and j==2 else W,o=smooth(step(78)*6-j))
  txt(show((78,''),(80,'두 원리만으로는 충분하지 않다'),(81,'좌표 변환   +   기존의 장 방정식'),(82,'서지정보가 없어도 전제는 남아 있다')),960,843,39,C)
def finale():
 if n<=94:
  axes(go(94))
  eq(show((91,'고전 역학'),(92,'빛의 속력이 달라진다'),(93,'모든 관성계에서 같은 광속'),(94,'로런츠 변환')), 'x′ = x − vt' if n<93 else 'x′ = γ (x − vt)' if n==94 else 'x′ = ±ct′','t′ = t' if n<93 else 't′ = γ (t − vx / c²)' if n==94 else 'x = ±ct','c − v ≠ c' if n==92 else '')
 elif n==96:fields()
 elif n<100:
  branch()
  txt(show((95,""),(97,'물리 법칙은 모든 관성계에서 동일하다'),(98,'시공간의 구조를 다시 묻다'),(99,'두 원리에서 여러 결과로')),960,846,34,Y,o=go(n))
 else:
  paperx=[389,960,1531]
  for j,x in enumerate(paperx):
   txt(['전자기 유도','공간과 시간','전기장과 자기장'][j],x,631,44,[D,Y,C][j])
   if j<2:arrow((x+174,418),(x+380,418),D,5)
  rect(219,383,189,74,B);rect(219,383,95,74,A);ring(496,420,64,Y)
  clock(960,420,110,step(n)*10,Y)
  for i in [-1,0,1]:
   ring(1531+105*i,370,24,H);dot(1531+105*i,370,6,H);arrow((1531+105*i,418),(1531+105*i,510),C,5)
  txt('측정값은 달라져도 물리 법칙은 같다',960,799,48,W,o=go(101))
if __name__=='__main__':
 for i in map(int,sys.argv[1:] or range(16)):export(i)
