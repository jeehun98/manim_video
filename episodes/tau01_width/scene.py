from pathlib import Path
import sys,json,math,textwrap,bisect
import numpy as np
from PIL import Image,ImageDraw

D=Path(__file__).resolve().parent
root=D.parents[1]
sys.path.insert(0,str(root))
from episodes.tensor02_rank.scene import sprite,sized,B,M,V,W,G,S,NAVY,bg
caps=json.loads((D/'timing.json').read_text('utf8'))['captions']
capstarts=[a for a,b,s in caps]
def frame(f,res):
 sec=f/30
 sc=res/9
 im=Image.new('RGB',(res,round(16*sc)),bg)
 draw=ImageDraw.Draw(im)
 def xy(p):return round((4.3+p[0])*sc),round((8-p[1])*sc)
 def line(a,b,c,w=.04):
  draw.line([xy(a),xy(b)],fill=c,width=max(1,round(sc*w)))
 def dot(p,c,r=.105):
  x,y=xy(p);r*=sc
  draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
 def txt(s,y,c=W,z=34,x=0):
  if s.startswith('θ =') or s.startswith('W = 1.'):
   for i,ch in enumerate(s):
    if ch!=' ':txt(ch,y,c,z,(i-(len(s)-1)/2)*.295)
   return
  spec=(s,c,z,7.08,0,0)
  img=sized(spec,round(sprite(spec).width*sc/160))
  a,b=xy((x,y));a-=img.width//2;b-=img.height//2
  assert a>=0 and a+img.width<=res and b>=0 and b+img.height<sc*(15.1 if y<-5 else 12.45),(sec,s)
  im.paste(img,(a,b),img)
 def ease(start,dur):
  u=min(1,max(0,(sec-start)/dur));return u*u*(3-2*u)
 def state(seq):return next(v for a,v in reversed(seq) if sec>=a)

 t=sec
 E=ease
 pi=math.pi
 def unit(a):return np.exp(1j*a)
 def pt(z):return z.real,z.imag
 def path(z,c,w=.05):
  pts=[xy(pt(q)) for q in z]
  if len(pts)>1:draw.line(pts,c,max(1,round(sc*w)),joint='curve')
 def mark(z,c=G,r=.093):dot(pt(z),c,r)
 def arc(o,r,a=0,h=2*pi,c=B,w=.05):
  path(o+r*unit(np.linspace(a,a+h,2+int(abs(h)*52))),c,w)
 def num(s,x,y,c=G):
  for i,ch in enumerate(s):txt(ch,y+(-.16 if ch=="." else .17 if ch=="°" else 0),c,32,x+.265*(i-(len(s)-1)/2))
 def measure(x,d,y):
  for j in [-1,1]:
   a=x+j*d/2
   line((a,y-.11),(a,y+.11),G)
  line((x-d/2,y),(x+d/2,y),G)
 def pair(top,bottom):
  txt(top,-1.96,W,32)
  txt(bottom,-3.27,G,39)
 title=state([(0,'원의 크기가 바뀌어도'),(9,'지름과 반지름'),(13,'왜 기준이 다를까?'),(18,'폭이 일정하면 원일까?'),(23,'정삼각형에서 출발하기'),(30,'뢸로 삼각형'),(40,'회전해도 같은 폭'),(45,'정폭도형'),(53,'한 점에서 같은 거리'),(66,'반지름을 기준으로 본 둘레'),(78,'한 바퀴의 길이'),(83,'호의 길이와 회전각'),(95,'하나의 기준, 반지름'),(100,'그렇다면 π의 의미는?'),(104,'뢸로 삼각형의 둘레'),(117,'폭이 같으면 둘레도 같다'),(123,'바르비에 정리'),(126,'반지름과 폭'),(133,'AI와 텐서 기하학'),(138,'한 비트를 공유하는 비용'),(146,'경계의 점을 늘리면'),(155,'서로 다른 모양, 같은 극한')])
 txt(title,6.34,W,34)
 line((-3.7,5.77),(3.7,5.77),NAVY)
 line((-3.7,5.77),(-3.7+7.4*t/164,5.77),G)
 a,b,s=caps[bisect.bisect_right(capstarts,f)-1]
 txt('\n'.join(textwrap.wrap(s,17,break_long_words=False)),-5.76,W,28,-.13)
 split=E(48,2)-E(53,1.6)+E(115.5,1.6)
 d=4.52-1.61*split-1.5*(E(4,1.7)-E(6,2))
 O=1.97j
 R=O+1.85*split
 C=O-1.85*split
 ang=2*pi*(E(35,10)+.5*E(45,7)+.5*E(52,2)+E(119,7))
 v=unit(pi/2+ang+np.arange(3)*2*pi/3)/math.sqrt(3)
 def tri(n):
  return np.array([v[k]+unit(ang+pi/2+k*2*pi/3+pi+np.arange(n)*pi/(3*n)-pi/6) for k in range(3)]).flatten()
 raw=tri(240)
 lo,hi=raw.real.min(),raw.real.max()
 R-=d*(lo+hi)/2
 if t<23 or 48<t<104 or t>=115.5:
  sweep=2*pi
  if 53<=t<60:sweep*=E(54,5.4)
  if 48<t<53:sweep*=E(49,1.6)
  if t>=115.5:sweep*=E(116.5,1.4)
  arc(C,d/2,0,sweep,B if t<138 else S)
  if t<18 or 53<=t<104 or 126<=t<130:
   theta=state([(0,0),(9,.84*E(9,2)+1.7*E(11,2)-2.54*E(14,2)),(53,sweep+pi*E(60,5)-pi*E(65,2)),(67,0),(83,1.25*E(83,2)+ (2*pi-1.25)*E(87,2.5)-pi*E(90,1.6)-pi/2*E(92,1.8)),(100,pi/2*(1-E(100,2))),(126,0)])
   end=C+d/2*unit(theta)
   if t<18 or 66<=t<78 or 100<=t<104:
    path([C-d/2,C+d/2],S,.055)
    if t<9 or 66<=t<73 or 100<=t<104:txt('d',C.imag-.4,S,31,-1.1)
   if t>=9:
    path([C,end],G,.065)
    mark(end)
    if 83<=t<100:
     path([C,C+d/2],S)
     arc(C,d/2,0,theta,M,.092)
     arc(C,.42,0,theta,G)
    if 66<=t<83 or 95<=t<100 or 126<=t<130:
     z=(C+end)/2+.39j
     txt('r',z.imag,G,32,z.real)
   mark(C,W)
   if 53<=t<66:
    txt('O',C.imag-.32,W,24,C.real-.23)
    txt('P',end.imag+.34*math.sin(theta),G,24,end.real+.34*math.cos(theta))
    for j in range(36):
     if 2*pi*j/36<=sweep:mark(C+d/2*unit(2*pi*j/36),M,.056)
  if 18<=t<23: 
   u=unit(pi*E(18,4.8))
   for j in [-1,1]:
    z=C+j*u*d/2
    path([z-2.62j*u,z+2.62j*u],S)
    mark(z)
   path([C-u*d/2,C+u*d/2],G)
  if split>.96 and t<138:measure(C.real,d,-.13)
 if 23<=t<53 or t>=104:
  p=R+d*v
  if t<31 or 105<=t<113:
   path([*p,p[0]],S,.028)
  for k,q in enumerate(p):
   h=pi/3*(E(25+k*1.55,1.5) if t<31 else 1)
   start=ang+pi/2+k*2*pi/3+pi-pi/6
   color=[M,V,B][k] if t<33 or 105<=t<117 else M
   arc(q,d,start,h,color if t<138 else S,.059)
   if 25+k*1.55<=t<26.55+k*1.55 or (k==0 and 105<=t<113):
    path([q,q+d*unit(start+h)],G)
    mark(q,G,.13)
    if t>=105:
     path([q,q+d*unit(start)],G)
     arc(q,.69,start,h,G)
     txt('60°',q.imag-1.13,G,29)
     txt('w',2.53,G,31,1.65)
  if t<33:
   for q in p:mark(q,W)
  if 33<=t<53 or 117<=t<133:
   for j in [raw.real.argmin(),raw.real.argmax()]:
    z=R+d*raw[j]
    path([z.real+O-2.67j*min(1,d/4),z.real+O+2.67j*min(1,d/4)],S,.028)
    mark(z)
   measure((R+d*(hi+lo)/2).real,d,-.13 if split>.96 else -1.04)
   assert abs(hi-lo-1)<.00001
 if t<53:
  if 33<=t<48:
   txt('회전각',-1.99,S,29,-1.28)
   num(str(round(ang*180/pi))+'°',.98,-1.99)
   txt('폭   w = 1.000',-3.22,G,40)
  else:pair(*state([(0,('원주율','π = 3.14159…')),(3,('둘레 C  ÷  지름 d','C / d = π')),(9,('중심에서 원 위의 점까지','d = 2r')),(13,('원의 정의         원주율','r              C / d')),(18,('두 평행선 사이의 거리','모든 방향에서  w = d')),(23,('한 변의 길이  w','정삼각형')),(25,('꼭짓점 하나를 중심으로','반지름 w인 원호')),(30,('세 원호로 닫힌 경계','뢸로 삼각형')),(48,('원                     뢸로 삼각형','같은 폭  w'))]))
 elif t<105:
  if 87<=t<89.5 or 90<=t<91.6 or 92<=t<93.8:
   pair('호의 길이와 함께 변하는 각','θ = s / r')
  else:pair(*state([(53,('중심 O에서 거리 r인 점 P','|OP| = r')),(60,('평면에서 O와 r > 0을 고정','|OP| = r')),(66,('지름 d = 2r','C / d = π')),(70,('C = π × 2r','C / r = ?')),(73,('C / r = 2π','2π ≈ 6.283')),(78,('타우','τ = 2π')),(80,('C / r = τ','C = τr')),(83,('호의 길이 s  ÷  반지름 r','θ = s / r')),(87,('한 바퀴','θ = τ')),(90,('반 바퀴','θ = τ / 2')),(92,('사분의 일 바퀴','θ = τ / 4')),(95,('거리          둘레          회전각','r          τr          s / r')),(100,('지름에서 폭으로','C / d = π'))]))
 elif t<138:
  if 113<=t<117:
   for k,c in enumerate([M,V,B]):
    x=(k-1)*2.27
    line((x-1,-1.4),(x-1+2*E(113+.45*k,.55),-1.4),c,.09)
    txt('πw / 3',-2.01,c,29,x)
   txt('3 × (πw / 3) = πw',-3.35,G,38)
  else:pair(*state([(105,('원호의 반지름 = 폭 w','60° = π / 3 rad')),(110,('원호 하나의 길이','w × π / 3')),(117,('πw                       πw','둘레가 같다')),(120,('평면의 모든 볼록 정폭도형','둘레 = πw')),(126,('원                       정폭도형','τr                     πw')),(130,('원에서는  w = 2r','τr = πw')),(133,('평면의 점들이 한 비트를 공유하면','공유 비용은?'))]))
 else:
  n=state([(138,1),(143,2),(146,3),(148,4),(149,6),(150,8),(151,12),(152,24),(153,48),(154,96)])
  for k,(o,points,c) in enumerate([(C,C+d/2*unit(pi/2+np.arange(3*n)*2*pi/(3*n)),B),(R,R+d*tri(n),M)]):
   path([*points,points[0]],c,.046)
   for z in points:
    mark(z,c,.17 if n==1 else max(.025,.12/math.sqrt(n)))
    if n==1:txt('1',z.imag,bg,19,z.real)
   val=sum(abs(points-np.roll(points,1)))/(2*d)
   assert val<pi/2 and (n<96 or abs(val-pi/2)<.00004)
   num(f'{val:.5f}',o.real,-.79,c)
  txt('폭 1   ·   각 '+str(3*n)+'점',4.83,S,27)
  txt('평면 볼록껍질의 반둘레' if t<146 else '한 비트의 공유 비용',-1.79,W,31)
  txt('H = 둘레 / 2' if t<146 else 'H → π / 2' if t<155 else 'H → πw / 2   (폭 w)',-2.86,G,37)
  txt('볼록 유클리드 차트 · 대각 가격의 공동 볼록성' if t<146 else ('π / 2 ≈ 1.57080' if t<155 else '둘레 πw의 절반'),-3.94,S,23)
 return im

