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
import json
from math import pi,sin,cos
from functools import cache
R='#ff696b';A='#539cfe';V='#ba9afa';BG='#0b1020';G='#303e58';Y='#ffd166'
rows=json.loads(Path('timing.json').read_text(encoding='utf8'))
starts=[a for a,b,s in rows];ends=[b for a,b,s in rows]
def T(s,y,z=44,c=W,x=517,w=894,o=1):txt(s,x,y,z,c,False,o,w)
def M(s,x,y,z=65,c=W,o=1):mathtext(s,x,y,z,c,o,890)
def ring(x,y,r,c,w=5,o=1):
 ink(c,o);ctx.set_line_width(w);ctx.arc(x,y,r,0,2*pi);ctx.stroke()
def arrow(a,b,c=Y,w=6):
 x,y=b;u=math.atan2(y-a[1],x-a[0]);line(a,b,c,w)
 for h in (u-.52,u+.52):line(b,(x-27*cos(h),y-27*sin(h)),c,w)
def q(i,a=0,b=1):return smooth(((t-starts[i-1])/(ends[i-1]-starts[i-1])-a)/(b-a))
def pick(*pairs):return next(v for i,v in reversed(pairs) if n>=i)
def ball(x,y,r,c):
 g=cairo.RadialGradient(x-r*.32,y-r*.42,r*.03,x,y,r)
 for k,m in [(0,1.44),(.53,1), (1,.56)]:g.add_color_stop_rgb(k,*[min(1,v*m) for v in rgb(c)])
 ctx.arc(x,y,r,0,2*pi);ctx.set_source(g);ctx.fill()
def title(s):T(s,300,65)
def boxes():
 title(pick((1,'두 상자 속의 공'),(2,'한쪽만 열어도'),(4,'이미 정해진 두 색'),(5,'얽힘도 같을까?')))
 for j,c in enumerate([R,A]):
  x=517+(2*j-1)*(182+98*q(1,.55,.94));y=880
  op=1-q(1,.23,.61)+q(2,j*.46,.32+j*.46)
  rect(x-153,y-160,306,270,G)
  ball(x,y-15-288*op,94,c)
  rect(x-153,y-160,306,270,'#936843',1)
  rect(x-153,y-160,306,16,'#dfb77a')
  rect(x-25,y-143,50,253,'#bd915b')
  rect(x-168,y-203,336,43,'#d6a363',1-op)
  T(['첫 번째 상자','두 번째 상자'][j],1083,40,D,x)
 if n>=2:T(pick((2,'빨간 공을 확인하면  →  다른 쪽은 파란 공'),(3,'고전적인 상관관계'),(4,'상자를 열기 전부터 같은 결과'),(5,'측정 방향을 바꾸어 본다면?')),1334,44,Y,o=q(2,.46,.85))
def directions():
 title('어느 방향으로 잴까?' if n==6 else '같은 방향, 반대 결과')
 for j,x in enumerate([278,756]):
  y=798;sel=int(min(2,q(7)*3)) if n==7 else 0
  ring(x,y,150,G,3)
  for i in range(3):
   a=2*pi*i/3;dx,dy=sin(a),-cos(a)
   arrow((x,y),(x+149*dx,y+149*dy),Y if sel==i else D,6)
   M('ABC'[i],x+215*dx,y+218*dy,52,Y if sel==i else W)
  ball(x,y,45,[R,A][(j+int(sel==2))%2] if n==7 else V)
  T(['입자 1','입자 2'][j],1106,42,D,x)
 if n==6:
  ink(Y);ctx.set_line_width(6);ctx.arc(278,798,93,-pi/2,-pi/2+2*pi/3*q(6,0,.6));ctx.stroke()
  M('120°',517,1243,79,Y,o=q(6,0,.5))
 T('스핀 ½  ·  싱글렛 상태',1395,42,H)
def table():
 title(pick((8,'정답이 정해져 있다면'),(10,'두 색으로 세 칸 채우기'),(11,'방향을 바꾸어 선택하면'),(12,'서로 다른 방향 6쌍'),(13,'반대일 확률의 하한')))
 dy=150*(1-q(12,0,.45))
 xs=[352,563,774]
 for i,x in enumerate(xs):M('ABC'[i],x,437+dy,52,Y)
 for j in range(2):
  y=550+dy+171*j;T('입자 '+str(j+1),y,38,D,149)
  for i,x in enumerate(xs):
   ring(x,y,59,G,4);r=q(9,.42*j+.11*i,.42*j+.11*i+.22)
   if r:ball(x,y,49*r,[R,A][int(i==2)^j])
   else:M('?',x,y,53,D)
   if n==10 and not j and i<2:ring(x,y,68,Y,6,q(10,.15,.55))
 if n==11:
  k=int(q(11)>.5);x=xs[k];z=xs[1-k]
  for X,Y0 in [(x,550+dy),(z,721+dy)]:ring(X,Y0,66,Y)
  line((x,550+dy+57),(z,721+dy-57),Y,6)
  M(['A → B','B → A'][k],517,1165,73,Y)
 if n<12:
  T(pick((8,'방향마다 미리 정해 둔 색'),(9,'같은 열의 두 색은 항상 반대'),(10,'적어도 두 칸은 같은 색'),(11,'두 경우 모두 반대')),1334,45,C)
  return
 for h,(i,j) in enumerate(itertools.permutations(range(3),2)):
  x=225+292*(h%3);y=917+153*(h//3);opp=i<2 and j<2
  if q(12,0,.55)*6<h:continue
  M('ABC'[i]+'  '+ 'ABC'[j],x,y,43,Y if opp else D)
  for k,b in enumerate([i==2,j!=2]):ball(x-31+62*k,y+56,23,[R,A][b])
  if opp:line((x-73,y+95),(x+73,y+95),Y,5)
 M('2 / 6  =  1 / 3',517,1294,73,Y,o=q(12,.49,.87))
 T('이 예에서 반대인 두 쌍' if n==12 else '국소 정답표  ·  독립적이고 균등한 선택' if q(13)<.55 else '세 칸이 모두 같으면  6 / 6',1420,39,D)
def bars():
 title('서로 다른 방향에서')
 T('두 결과가 반대일 확률',446,48,D)
 for j,(s,c,v) in enumerate([('정답표의 최솟값',Y,1/3),('양자역학의 예측',C,.25)]):
  y=656+274*j;u=q(14,0,.62) if j else 1
  T(s,y-68,42,c,330);M(['1 / 3','1 / 4'][j],800,y-68,61,c)
  rect(130,y,770,46,G);rect(130,y,v*1540*u,46,c)
 line((130+1540/3,637),(130+1540/3,1020),Y,3)
 M('1 / 4   <   1 / 3',517,1174,86,W,o=q(14,.44,.9))
 T(pick((14,'120°에서  (1 + cos 120°) / 2'),(15,'실험에서도 벨 부등식 위반'),(16,'국소적인 정답표로는 설명할 수 없다')),1367,41,C)
def vec(x,y,swap=0,sign=0,r=1):
 for k in [-1,1]:
  a=x+k*109*r;line((a,y-126*r),(a,y+126*r),D,5)
  for l in [-1,1]:line((a,y+l*126*r),(a-k*26*r,y+l*126*r),D,5)
 for j in [0,1]:
  a=x+(1-2*j)*50*r*sin(pi*swap);b=y+(2*j-1)*62*r*(1-2*swap)
  M('αβ'[j],a,b,int(92*r),[H,Y][j])
  if sign and j:M('−',a-61*r,b,round(62*r),Y,sign)
def unknown():
 title('값을 몰라도 보낼 수 있을까?')
 T('송신자',518,45,D,250);T('수신자',518,45,D,789)
 vec(250,826);M('?',789,826,125,D)
 arrow((413,825),(628,825),C)
 if n>=19:
  M('α, β',517,723,52,W)
  if n>=20:line((447,668),(590,772),R,8,q(20,0,.4))
 T(pick((17,'미지의 양자 상태'),(18,'두 성분으로 표현한 한 큐비트'),(19,'성분의 값을 직접 읽어 보내기?'),(20,'한 번의 측정으로는 알 수 없는 두 값'),(21,'값을 읽지 않고 상태를 복원하려면?')),1240,42,C)
 M('|α|² + |β|² = 1',517,1391,53,D,o=q(18,0,.6))
def pair():
 title('두 입자를 함께 측정' if n==23 else '미리 나누어 가진 얽힘')
 T('송신자',510,43,D,290);T('수신자',510,43,D,825)
 x=517-107*q(22);z=648+177*q(22)
 for i in [-1,1]:
  ink(V);ctx.set_line_width(5);ctx.move_to(x,805);ctx.curve_to(x+100,805+i*81,z-100,805-i*81,z,805);ctx.stroke()
 for a in [x,z]:ball(a,805,55,V)
 vec(182,805,r=.68)
 T('입력',1100,39,H,182);T('얽힌 쌍',1100,39,V,635)
 if n==23:
  ring(294,805,218,Y,6,q(23,0,.5));T('벨 기저 측정',1230,54,Y,o=q(23,.25,.65));T('입력과 송신자 쪽 입자',1354,39,D,o=q(23,.25,.65))
 else:T('새로 준비한 최대 얽힘 상태  Φ⁺',1280,44,V)
def options():
 title('네 가지 측정 결과')
 T('결과에 따른 수신자의 상태',431,43,D)
 for i in range(4):
  x=286+(i%2)*452;y=706+437*(i//2)
  M(format(i,'02b'),x,y-154,65,C)
  if q(24,0,.73)*4>=i:vec(x,y+25,i%2,i//2,.86)
 T('각 결과의 확률은  1 / 4',1435,43,D)
def restore():
 title('위치를 되돌리면' if n==25 else '부호를 되돌리면' if n==26 else '값을 몰라도 복원 가능')
 k=n==26;u=q(26,.08,.65) if k else q(25,.42,.78)
 vec(517,820,0 if k else 1-u,1-u if k else 0,1.62)
 T('10    부호 반전' if k else '01    위치 교환',486,47,C)
 T('원래 순서로 복원' if n==25 else '원래 부호로 복원' if k else '필요한 정보는 보정 방법',1210,51,Y,o=u)
 if n==27:T('α와 β의 값은 여전히 미지수',1382,40,D)
def finish():
 title('두 비트로 보정 방법 전달' if n==28 else '양자 순간이동')
 T('송신자',510,45,D,231);T('수신자',510,45,D,802)
 dot(231,796,98,G);M('01',231,796,66,C,1-q(30,0,.35))
 if n>=30:M('∅',231,796,75,D,q(30,0,.35))
 T('입력 소실' if n>=30 else '측정 결과',1011,40,D,231)
 u=q(28,.05,.49);v=q(28,.52,.86)
 arrow((353,796),(627,796),D,5)
 M('01',366+245*u,712,56,C,1-q(28,.52,.72))
 vec(802,796,1-v)
 T('보정 완료' if v==1 else '조건부 상태',1011,40,C,802)

 T('고전 통신',900,32,D,491)
 if n==30:
  T('입력 상태는 측정으로 소실',1210,46,Y)
  T('고전 통신의 속도 한계  ≤  c',1365,44,W,o=q(30,.41,.69))
 else:
  T('공유한 얽힘   +   고전 정보 2비트',1220,43,V)
  T('두 성분의 값을 읽지 않고 상태 복원',1375,42,C,o=q(29,0,.6))

@cache
def captions(s):
 a=s.split()
 def split(words,limit):
  body=' '.join(words)
  if len(body)<=limit:return [body]
  cut=min(range(1,len(words)),key=lambda i:abs(len(' '.join(words[:i]))-len(body)*.5)-(3 if words[i-1].endswith(',') else 0)+(6 if words[i-1] in ['두','세','한','다른','최소','네','여섯','각','같은','서로','수'] else 0))
  return split(words[:cut],limit)+split(words[cut:],limit)
 return [(chunk,split(chunk.split(),19)) for chunk in split(a,35)]
def draw(context,time):
 global ctx,t,n
 ctx=context;ctx.identity_matrix();ctx.scale(ctx.get_target().get_width()/1080,ctx.get_target().get_height()/1920)
 def paint(v):
  global n,t
  t=v;n=bisect.bisect_right(starts,t)
  ink(BG);ctx.paint()
  T('QUANTUM   /   TELEPORTATION',129,32,V)
  line((103,194),(930,194),G);line((103,194),(103+827*t/179,194),V,5)
  for k,fn in [(5,boxes),(7,directions),(13,table),(16,bars),(21,unknown),(23,pair),(24,options),(27,restore),(31,finish)]:
   if n<=k:fn();break
 i=bisect.bisect_right(starts,time);a,b,s=rows[i-1]
 if i in (6,8,14,17,22,24,25,28) and time-a<.31:
  paint(a-.001);ctx.push_group();paint(time);ctx.pop_group_to_source();ctx.paint_with_alpha(smooth((time-a)/.31))
 else:paint(time)
 chunks=captions(s);pos=(time-a)/(b-a)*sum(len(c) for c,_ in chunks)
 for chunk,lines in chunks:
  pos-=len(chunk)
  if pos<0:break
 line((90,1507),(940,1507),G)
 for i,s in enumerate(lines):T(s,1646+67*(i-(len(lines)-1)/2),51,W,503,880)
class Teleportation(Scene):
 def __init__(self,**kw):super().__init__(camera_class=FilmCamera,**kw)
 def construct(self):
  self.camera.clock=ValueTracker();self.add(self.camera.clock)
  self.play(self.camera.clock.animate.set_value(179),run_time=179,rate_func=linear)
def check():
 times=[1,10,31,54,61,73,82,107,127,135,141.49,145.78,154,166,178]
 out=Image.new('RGB',(1350,1440))
 for i,v in enumerate(times):
  surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,270,480);draw(cairo.Context(surf),v)
  out.paste(Image.frombuffer('RGBA',(270,480),surf.get_data(),'raw','BGRA',0,1),(i%5*270,i//5*480))
 out.save('check.jpg',quality=94)
 for a,b,s in rows:
  assert ' '.join(' '.join(ls) for _,ls in captions(s))==s
  assert max(len(ls) for _,ls in captions(s))<=3
if __name__=='__main__':check()
