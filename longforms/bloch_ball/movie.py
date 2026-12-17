import os,re,sys,bisect,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera, Circle, Polygon, VMobject,ValueTracker,TAU,linear
from pathlib import Path
S=Path('bloch.srt').read_text(encoding='utf-8-sig')
def sec(a):
 h,m,s,f=map(int,re.split('[:,]',a));return h*3600+m*60+s+f/1000
tim=[0]+[sec(a) for a in re.findall(r'^(\d\d:\d\d:\d\d,\d+)',S,re.M)]+[709.103]
assert len(tim)==134
W='eef6ff';G='ffca65';X='4be1d0';Y='ff829c';Z='8dacf9';M='a1b4cc';D='344a65';B='091322'
cam=Camera(pixel_width=1920,pixel_height=1080)
buf=cam.pixel_array
c=cam.get_cairo_context(buf);c.identity_matrix();c.set_line_cap(1);c.set_line_join(1)
clock=ValueTracker()
cache=functools.lru_cache
@cache(None)
def rgb(h):return tuple(int(h[j:j+2],16)/255 for j in (0,2,4))
def ink(h,a=1):c.set_source_rgba(*rgb(h),a)
@cache(100)
def font(size,kind):return ImageFont.truetype('C:/Windows/Fonts/'+['malgunbd.ttf','cambria.ttc','segoeui.ttf'][kind],size)
@cache(750)
def glyph(s,size,k):
 f=font(size,k);l,t,r,b=f.getbbox(s);im=Image.new('L',((r-l+11)//4*4,b-t+8));ImageDraw.Draw(im).text((4-l,4-t),s,font=f,fill=255)
 return cairo.ImageSurface.create_for_data(bytearray(im.tobytes()),cairo.FORMAT_A8,*im.size)
def txt(x,y,s,n=40,h=W,k=0,a=1,left=False):
 if not s or a<=0:return
 g=glyph(str(s).replace('−','–') if k==0 else str(s),n,k);ink(h,a);c.mask_surface(g,round(x if left else x-g.get_width()/2),round(y-g.get_height()/2))
def path(p,h=W,w=4,a=1,fill=False,dash=False):
 c.new_path();c.move_to(*p[0])
 for v in p[1:]:c.line_to(*v)
 ink(h,a)
 if fill:c.close_path();c.fill()
 else:
  if dash:c.set_dash([9,11])
  c.set_line_width(w);c.stroke();c.set_dash([])
def ln(p,q,*args,**kw):path([p,q],*args,**kw)
def dot(p,r=10,h=G,a=1):
 if r<=0:return
 c.new_path();c.arc(*p,r,0,tau);ink(h,a);c.fill()
def point(p,h=G,r=13):
 dot(p,r*2.3,h,.12);dot(p,r+4,B);dot(p,r,h);dot(p,r*.37,W)
def arrow(p,q,h=G,w=6):
 x,y=q;ang=atan2(y-p[1],x-p[0])
 if dist(p,q)<10:return
 ln(p,q,h,w);path([q]+[(x-21*cos(ang+i),y-21*sin(ang+i)) for i in (-.45,.45)],h,fill=True)
def clamp(x):return min(1,max(0,x))
def ease(x):
 x=clamp(x);return x*x*(3-2*x)
def ler(a,b,u):return a+(b-a)*u
def mix(p,q,u):return tuple(ler(a,b,u) for a,b in zip(p,q))
def f(a=0,b=1):return ease((u-a)/(b-a))
def step(j,a=0,b=1):return 1 if i>j else 0 if i<j else f(a,b)
def pct(p):return ('%.1f'%(100*p)).rstrip('0').rstrip('.')+'%'
def num(x):return ('%.2f'%(0 if abs(x)<.005 else x)).replace('-','−')
def rail(x,y,L,p,h=G,labels=('0','1')):
 ln((x,y),(x+L,y),D,12);ln((x,y),(x+L*p,y),h,10)
 for j in range(11):dot((x+L*j/10,y),4,W,.65)
 point((x+L*p,y),h)
 for j,s in enumerate(labels):txt(x+j*L,y+48,s,32,M)
def info(t,s='',r='',h=G):
 txt(1430,340,t,37,M);txt(1430,485,s,67,h,1);txt(1430,635,r,42,W,1)
def grid(x,y,L):
 for j in range(11):
  d=L*j/10;ln((x+d,y),(x+d,y-L),D,2,.56);ln((x,y-d),(x+L,y-d),D,2,.56)
 arrow((x,y),(x+L+50,y),X);arrow((x,y),(x,y-L-50),Z)
 txt(x+L+100,y,'p₁',45,X);txt(x,y-L-84,'p₂',45,Z)
chap={1:'확률은 어떤 모양일까?',6:'두 결과를 하나의 점으로',10:'확률에서 기댓값으로',16:'무엇을 늘릴까?',20:'전자와 스핀',27:'같은 확률, 다른 준비',32:'두 번째 좌표',35:'측정축을 돌리면',42:'두 좌표로 읽는 확률',47:'함께 가능한 확률',54:'모든 방향에서의 조건',58:'원판도 그림자일까?',63:'평면 밖의 측정',68:'단면을 쌓으면',74:'측정으로 위치 찾기',81:'표면과 내부',86:'두 상태를 섞으면',94:'좌표를 행렬에 담기',101:'한 칸에 두 실수',106:'켤레와 전치',110:'행렬에 남은 조건',115:'확률의 양 끝',120:'행렬로 확률 읽기',124:'다시, 하나의 확률'}
def base():
 ink(B);c.paint()
 j=max(q for q in chap if q<=i)
 txt(90,76,'확률의 표현에서 발견하는 양자역학',30,M,left=True)
 txt(1830-glyph(chap[j],35,0).get_width(),76,chap[j],35,W,left=True)
 ln((95,131),(1825,131),D,2);ln((95,131),(95+1730*T/tim[-1],131),X,4)
def beginning():
 if i<=5:
  p=.7 if i!=2 else .7+.27*sin(tau*u)
  txt(960,388,pct(p),122,G,1)
  rail(330,570,1260,p)
  if i==3:point((1212,570),G,13+18*sin(pi*u)**2)
  if i>=4:
   for j in range(1,5):
    v=clamp((i-4+u)*3-j*.32);x=330+1260*p
    ln((x,570),(x+220*v*cos(j*1.3+step(5)*pi),570+160*v*sin(j*1.3+step(5)*pi)),Z,3,.6,False,True)
   txt(960,852,'하나의 수로 충분할까?',47,W,a=step(4))
  else:
   for j in range(10):dot((690+60*j,765),16,X if j<7 else Z,clamp(13*(T/3.4)-j) if i!=2 else 0)
 elif i<=15:
  p=.5+.2*step(7)
  if i==8:p=ler(.7,0,f(0,.28))+f(.28,.96)
  if i==9:p=1-.65*f(0,.45)+.35*f(.45,1)
  if i==14:p=.7-.7*f(0,.22)+f(.22,.72)-.3*f(.72,1)
  if i<=13:
   grid(260,865,560)
   def P(t):return 260+560*t,305+560*t
   ln(P(0),P(step(8)),G,6);x,y=P(p)
   ln((260,y),(x,y),Z,4,dash=True);ln((x,865),(x,y),X,4,dash=True);point((x,y))
   txt(1430,244,'두 결과의 확률' if i<10 else '결과 × 확률',36,M)
   for j,(v,h) in enumerate([(p,X),(1-p,Z)]):
    yy=360+144*j;txt(1140,yy,['A','B'][j] if i<10 else ['+1','−1'][j],46,h);ln((1230,yy),(1600,yy),D,24);ln((1230,yy),(1230+370*v,yy),h,24);txt(1720,yy,pct(v),39,h)
   txt(1430,715,'p₁ + p₂ = 1' if i<=9 else 'E = (+1) p₁ + (−1) p₂',53,W,1)
   if i>=11:txt(1430,843,'0.7 − 0.3 = 0.4',59,G,1,a=step(11))
   if i==13:
    for j,h in enumerate([X,Z,G]):
     v=clamp(3*u-j);xx=[1252,1412,1560][j]
     if v:ln((xx-55,895),(xx-55+110*v,895),h,5)
   if i==10:
    for j,h in enumerate([X,Z]):dot((1140,360+144*j),58,h,.23*sin(pi*clamp(2*u-j))**2)
   if i==12:
    for j in range(20):dot((1120+j*32,599),9,X if j%10 in [0,1,3,5,6,7,9] else Z,clamp(23*u-j))
  else:
   v=step(14,0,.32);a=mix((260,305),(360,554),v);b=mix((820,865),(1560,554),v)
   ln(a,b,G,7);point(mix(a,b,p))
   for t,s in [(0,'−1'),(.5,'0'),(1,'+1')]:txt(360+1200*t,622,s,40,M,a=v)
   txt(960,373,'E = '+num(2*p-1),76,G,1)
   txt(960,788,'P(+) = (1 + E) / 2 = '+pct(p),58,X,1,a=step(15))
 elif i<=19:
  a=step(17);b=step(18,.37,.85);v=1-step(19)
  ang=T*.6;pts=[(655+300*cos(ang+j*tau/3),600+100*sin(ang+j*tau/3)) for j in range(3)]
  pts+=[(655,231)]
  start=[(310,624),(1000,624),(655,624),(655,624)]
  pts=[mix(start[j],q,(a if j<3 else b)*v) for j,q in enumerate(pts)]
  for j in range(4):
   for k in range(j):ln(pts[j],pts[k],M,4)
  path(pts[:3],X,a=.25,fill=True)
  if b:path([pts[0],pts[1],pts[3]],Z,a=.32*b*v,fill=True)
  for j,q in enumerate(pts):dot(q,15,[X,Z,G,Y][j],1 if j<2 else a*v if j==2 else b*v)
  info('결과의 수' if i<19 else '결과는 두 가지로 유지',('2 → 3 → 4' if i<19 else '2'), 'Σ pᵢ = 1' if i<19 else '측정 방향을 바꾸면?'.replace('측정 방향을 바꾸면?','z → x'))
 elif i<=23:
  o=(570,553)
  if i==21:
   for k in range(8):
    a=T*2+k*pi/4;ln(o,(570+255*cos(a),553+95*sin(a)),X,7)
   path([(570+255*cos(t),553+95*sin(t)) for t in np.linspace(0,tau,80)],X,7)
   arrow(o,(570,231));info('회전하는 물체','L','')
  else:
   dot(o,111+10*sin(3*T),Z,.12);dot(o,71,Z);txt(*o,'e⁻',64,B)
   arrow((570,462),(570,462-207*step(20)),G)
   info('전자의 고유 각운동량','spin','s = 1 / 2')
   if i==23:txt(1430,800,'고전적인 자전과 구별',36,Y)
 elif i<=31:
  a=pi/2*(1-step(29)) if i>=27 else pi/2+(sin(T*1.6) if i==25 else 0)
  d=(cos(a),-sin(a));o=(525,559)
  for j,h in [(1,X),(-1,Y)]:
   q=(525+j*255*d[0],559+j*255*d[1]);dot(q,56,h,.18);txt(*q,'+1' if j==1 else '−1',44,h)
  dot(o,116,D);dot(o,108,B);arrow(o,(525+88*d[0],559+88*d[1]),G)
  for k in range(9):
   v=(T*.66+k/9)%1;sign=1 if k%2 else -1
   col=W
   if i>=27:
    group=k%2;col=[X,Y][group]
    sign=(1 if group==0 else -1) if a<.01 else (1 if (k//2+int(T*.66+k/9))%2 else -1)
   dot(mix((128,559),o,v*2) if v<.5 else (525+sign*255*d[0]*(2*v-1),559+sign*255*d[1]*(2*v-1)),7,col)
  txt(525,903,'측정축   n',35,M)
  if i<27:
   info('자기장과 측정 방향' if i==24 else '스핀 측정','+1   /   −1','s = 1 / 2')
   if i==24:
    for j in [-2,-1,1,2]:
     xx=525+j*76;arrow((xx,675),(xx,675-240*f()),Z,3)
  else:
   for j in range(2):
    p=(1+(-1)**j*cos(a))/2;h=[X,Y][j];y=417+266*j
    txt(1130,y,'AB'[j],52,h);rail(1230,y,400,p,h);txt(1750,y,pct(p),42,h)
    for k in range(10):
     side=1 if k<round(p*10) else -1
     dot((1230+44*k,y+101),14,h,.15)
     txt(1230+44*k,y+101,'+' if side==1 else '−',28,h,1,clamp((T-tim[27])*2-k))
   txt(1430,265,'각각 새로 준비한 입자 · P(+)',34,M)

# Use Manim paths in scene units, projected into the Cairo camera.
ring=Circle(radius=1)
square=Polygon(*[np.array([x,y,0.]) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
unit=np.array([ring.point_from_proportion(k/128)[:2] for k in range(129)])
def axes(o,R,a=1):
 x,y=o
 for j in range(-4,5):
  d=R*j/4
  ln((x-R,y+d),(x+R,y+d),D,1.6,.53*a);ln((x+d,y-R),(x+d,y+R),D,1.6,.53*a)
 arrow((x,y+R*1.13),(x,y-R*1.13),Z,4);txt(x-38,y-1.13*R,'z',46,Z,1)
 if a:
  arrow((x-R*1.13*a,y),(x+R*1.13*a,y),X,4);txt(x+1.16*R,y+40,'x',46,X,1,a)
 for j in [-1,1]:
  txt(x-49,y-j*R,str(j),26,M,1);txt(x+j*R,y+41,str(j),26,M,1,a)
def gauge(e,label='양의 결과가 나올 확률'):
 p=(1+e)/2;h=Y if p>1.00001 or p<-.00001 else G
 txt(1415,608,label,32,M);txt(1415,729,pct(p),84,h,1)
 rail(1140,846,550,p,h,('0%','100%'))
def plane():
 o=(535,565);R=319
 def P(x,z):return o[0]+x*R,o[1]-z*R
 a=step(32);axes(o,R,a)
 if i<35:
  v=step(33,0,.63)
  for j,h in [(1,X),(-1,Y)]:
   q=P(j*v,0);point(q,h,15);txt(q[0]+j*33,487,'A' if j>0 else 'B',46,h)
   ln(q,o,h,3,.7,False,True)
  if i==34:
   info('두 측정의 기댓값','r = (x, z)','A (1, 0)     B (−1, 0)')
   for j in [-1,1]:arrow(o,P(j*f(),0),X if j==1 else Y)
  else:info('수직 측정은 동일','z = 0','A (1, 0)     B (−1, 0)' if i>=33 else 'P(+) = 50%')
  return
 if i>=58:
  dot(o,R,X,.12);path(unit*[R,-R]+o,X,5)
  if i<=59:
   v=step(58)
   for j in range(-9,10):
    z=j/10;w=sqrt(1-z*z);ln(P(-w,z),P(w,z),Z,2,.38)
    for k in (-1,1):dot(P(k*w*(1-v),z),6,G)
   ln(P(0,-v),P(0,v),G,10);info('원판의 그림자','(x, z) → z','' if i==58 else '3D → 2D ?')
  else:
   t=tau*step(62);arrow(P(-cos(t),-sin(t)),P(cos(t),sin(t)),G)
   point(o,Y,22);point(o,X,11);info('두 준비 상태','x = z = 0','C    50%       D    50%')
  return
 if 47<=i:
  v=step(48);b=step(56,0,.92)
  if b==0:pts=[P(x*v,z*v) for x,z,_ in square.get_vertices()]
  else:
   n=4+4*int(28*b*b);pts=[P(cos((2*j+1)*pi/n)/cos(pi/n),sin((2*j+1)*pi/n)/cos(pi/n)) for j in range(n)]
  path(pts,X,a=.11,fill=True);path([*pts,pts[0]],X,4,.85)
  if i==56:
   for j in [-1,1]:
    for k in [-1,1]:path([P(j,k)]+[P(j*cos(l),k*sin(l)) for l in np.linspace(0,pi/2,41)],Y,a=.19*(1-b),fill=True)
 if i<47:
  x,z=.8,.6
  angle=(T-tim[35])*.58 if i<=37 else .94+.37*sin(1.1*T)
  if i==42:angle*=1-f()
  if i==43:angle=0
  if i==44:angle=pi/2*f(0,.63)
  if i>=45:angle=pi/2+(T-tim[45])*.66
 elif i<=53:
  x=.8+.2*step(49);z=.6+.4*step(49)
  angle=(0 if i<50 or (i==50 and u<.49) else pi/2)-pi/4*step(51,0,.8)
 else:
  rad=sqrt(2)-(sqrt(2)-1)*step(55)
  angle=pi/4+tau*step(54)+tau*step(56)
  x,z=rad*cos(pi/4+tau*step(56)),rad*sin(pi/4+tau*step(56))
 d,e=cos(angle),sin(angle);v=x*d+z*e;q=P(x,z);foot=P(v*d,v*e)
 if 35<=i<=37:
  for k in range(25):
   t=k*pi/24;ln(o,P(cos(t),sin(t)),Z,2,.38*step(35,0,.85))
 if i not in (47,48):
  arrow(P(-1.08*d,-1.08*e),P(1.08*d,1.08*e),W,4)
  if i in (38,39):
   path([P(.26*cos(t),.26*sin(t)) for t in np.linspace(0,angle,32)],G,4);txt(*P(.38*cos(angle/2),.38*sin(angle/2)),'θ',35,G,1)
  ln(q,foot,M,4,.94,False,True)
  if dist(q,foot)>40 and abs(v)>.1:
   s=.061*(1 if z*d-x*e>0 else -1);l=-.061*(1 if v>0 else -1)
   path([P(v*d-e*s,v*e+d*s),P((v+l)*d-e*s,(v+l)*e+d*s),P((v+l)*d,(v+l)*e)],W,3)
  ln(o,foot,G if v<=1.00001 else Y,10);point(foot,G if v<=1.00001 else Y)
 arrow(o,q,Z,5);point(q,X)
 if i<=37:info('회전하는 측정축','θ = '+str(round(degrees(angle)%360))+'°','(x, z) → P(+)')
 elif i<=41:
  txt(1420,308,'E = x cos θ + z sin θ',59,W,1);txt(1420,450,'r · n = '+num(v),62,G,1,a=step(39))
  for j,(l,h,s) in enumerate([(x*d,X,'x cos θ'),(z*e,Z,'z sin θ')]):
   y=608+110*j;txt(1170,y,s,38,h,1);ln((1290,y),(1750,y),D,13);ln((1290,y),(1290+460*l,y),h,13)
  txt(1420,853,'정사영',44,G,a=step(41))
 elif i in (47,48):info('각 좌표의 범위','−1 ≤ x ≤ 1','−1 ≤ z ≤ 1')
 elif i>=54:info('가장 긴 그림자' if i<56 else '모든 방향에서 허용','|r| = '+num(hypot(x,z)) if i<56 else 'x² + z² ≤ 1','max (r · n) = |r|' if i<56 else '0 ≤ P(+) ≤ 1')
 else:
  txt(1415,278,'r = (0.8, 0.6)' if i<47 else 'r = (1, 1)' if i>=50 else 'r = ('+num(x)+', '+num(z)+')',54,X,1)
  txt(1415,393,'r · n = '+('√2' if i>=52 else num(v)),55,W,1)
  txt(1415,495,'P(+) = (1 + r · n) / 2',46,M,1)
  if i==50:
   txt(1415,194,'수평 측정' if u<.49 else '수직 측정',34,M)
  if i!=51:gauge(v,'허용 범위 초과' if i>=52 else '양의 결과가 나올 확률')

# Orthographic camera. The xz plane faces the viewer at azimuth zero.
O=(528,561);R=327
def view(az,el=.31,scale=1):
 global A
 A=np.array([[cos(az),sin(az),0],[-sin(az)*sin(el),cos(az)*sin(el),-cos(el)]])*R*scale
def Q(x,y,z):return (O[0]+A[0,0]*x+A[0,1]*y,O[1]+A[1,0]*x+A[1,1]*y+A[1,2]*z)
def coord(show=1):
 for j,(s,h) in enumerate(zip('xyz',[X,Y,Z])):
  if j==1 and not show:continue
  d=np.eye(3)[j];arrow(Q(*(-1.11*d)),Q(*(1.13*d)),h,3);q=Q(*(1.23*d));txt(*q,s,40,h,1)
def slice3(t,j=1,h=X,alpha=.17,w=3,opacity=1):
 r=sqrt(max(0,1-t*t));p=unit@np.delete(A,j,axis=1).T*r+A[:,j]*t+O
 if alpha:path(p,h,a=alpha,fill=True)
 path(p,h,w,opacity)
def shell(a=1):
 if a<=0:return
 g=cairo.RadialGradient(421,414,22,*O,R)
 for v,co,l in [(0,'528fbf',.36),(.65,'16518b',.32),(.94,'164073',.47),(1,'62b9eb',.5)]:g.add_color_stop_rgba(v,*rgb(co),l*a)
 c.set_source(g);c.arc(*O,R,0,tau);c.fill()
 for t in [-.8,-.55,-.28,0,.28,.55,.8]:slice3(t,2,Z,0,1.7,.38*a)
 for j in range(6):
  d=j*pi/6;v=A[:,0]*cos(d)+A[:,1]*sin(d);path(O+unit@np.stack([v,A[:,2]]),Z,1.7,.36*a)
 path(O+R*unit,'95cbff',3,.78*a)
def vec(r,h=G):
 q=Q(*r);arrow(O,q,h);point(q,h);return q
def space():
 az=.86*step(63)+.11*sin((T-tim[63])*.43)*step(63)
 view(az,.34*step(63))
 if i<68:
  slice3(0);coord(step(63))
  v=step(64)
  for j,h in [(1,X),(-1,Y)]:
   q=Q(0,j*v,0);ln(O,q,h,5,dash=True);point(q,h);txt(q[0],q[1]-51,'C' if j==1 else 'D',36,h)
  if i<66:info('평면 밖에서 측정','C   '+pct(.5+.5*v),'D   '+pct(.5-.5*v))
  else:info('세 번째 좌표','r = (x, y, z)','x² + y² + z² ≤ 1' if i==67 else 'C (0, 1, 0)    D (0, −1, 0)')
  return
 if i<71:
  y=.6*step(70,.02,.42)+.4*step(70,.57,.96)
  if i==68:y=.52*sin(pi*u)**2
  coord();slice3(0,1,X,.05,2,.45);slice3(y,1,G,.19,5)
  r=sqrt(max(0,1-y*y));p=Q(0,y,0);q=Q(0,y,r)
  ln(O,p,Y,8);ln(p,q,G,8);ln(O,q,W,3,dash=True);point(q)
  txt(1430,302,'R² + y² = 1',64,W,1)
  for j,(s,l,h) in enumerate([('y',y,Y),('R',r,G)]):
   yy=498+181*j;txt(1160,yy,s+' = '+num(l),46,h,1);ln((1320,yy),(1740,yy),D,15);ln((1320,yy),(1320+420*l,yy),h,15);point((1320+420*l,yy),h,9)
  txt(1430,856,'R = √(1 − y²)',51,M,1)
  return
 if i<=73:
  b=step(71,.66,1);shell(b)
  for j in range(31):
   y=1-j/15
   if j<=30*step(71,0,.84):slice3(y,1,X,.036*(1-b),2,.72*(1-.87*b))
  coord()
  if i==71:info('허용되는 단면의 합','x² + y² + z² ≤ 1','−1 ≤ y ≤ 1')
  elif i==72:info('두 기저 상태','1 qubit','|0⟩     |1⟩')
  else:info('블로흐 공','Bloch ball','|r| ≤ 1')
  return
 shell();coord()
 if i<=80:
  r=np.array([.3,.4,.5]);q=Q(*r)
  if i in [74,75,80]:
   vec(r*step(74))
   if i==74:info('하나의 상태','r = (0.3, 0.4, 0.5)','')
   else:
    t=tau*u;d=np.array([cos(t)*cos(.5*t),sin(t)*cos(.5*t),sin(.5*t)])
    v=d@r;arrow(Q(*-d),Q(*d),W,4);ln(q,Q(*(d*v)),M,3,dash=True);point(Q(*(d*v)),X)
    txt(1415,337,'r · n = '+num(v),64,X,1);gauge(v)
  else:
   a=step(77,0,.73);b=step(78,0,.4);v=step(78,.5,.93)
   if a:slice3(.5*a,2,G,.25-.19*b,4,.95-.66*b)
   L=sqrt(.66)
   if b:
    p=Q(.3,ler(-L,.4,v),.5);q2=Q(.3,ler(L,.4,v),.5)
    ln(p,q2,X,10,b);dot(p,8,X,b);dot(q2,8,X,b)
   if v:point(q,G,14*v)
   for j,(label,color,k) in enumerate([('z     75%     →     0.5',Z,a),('x     65%     →     0.3',X,b),('y     70%     →     0.4',Y,v)]):
    txt(1410,354+136*j,label,54,color,1,.15+.85*k)
   txt(1410,806,'상태 토모그래피' if i==79 else '측정 통계로 위치 복원',39,W)
 elif i<86:
  d=np.array([.6,0,.8]);l=.68+.32*step(82)-.4*step(84,0,.32)-.6*step(85,0,.32)
  if i==83:
   t=tau*u;d=np.array([.6*cos(t),.6*sin(t),.8])
  t=pi/2*(1-step(82)) + tau*step(84,.31,1)+tau*step(85)
  n=d*cos(t)+np.array([0,1,0])*sin(t);v=l*cos(t)
  arrow(Q(*-n),Q(*n),W,4);q=vec(d*l);foot=Q(*(v*n));ln(q,foot,M,4,dash=True);dot(foot,10,X)
  txt(1415,261,'순수 상태' if i==83 else '원점에서의 거리',36,M);txt(1415,367,'|r| = '+num(l),58,G,1);txt(1415,484,'Pmax = '+pct((1+l)/2),44,X,1);gauge(v)
 else:
  t=tau*step(91)+.35*step(92);phi=asin(.6)+.79*sin(t*2);a=np.array([cos(phi)*cos(t),cos(phi)*sin(t),sin(phi)]);b=np.array([-.8,0,.6])
  th=atan2(.6,-.8)+2*asin(.6)*step(90,0,.34)
  if i>=90:b=-a if i>=91 else np.array([cos(th),0,sin(th)])
  p=.5+.2*step(87,0,.38)
  if i==88:p=.7+.3*f(0,.2)-f(.2,.6)+.7*f(.6,1)
  if i==89:p=.7-.2*f()
  if i==90:p=.5+.5*f(.32,.5)-f(.5,.8)+.5*f(.8,1)
  if i>=91:p=.5+.28*sin((T-tim[91])*1.1)
  if i>=91:
   for k in range(int(62*step(91))):
    z=(k+.5)/62;d=np.array([sqrt(1-z*z)*cos(2.4*k),sqrt(1-z*z)*sin(2.4*k),z]);ln(Q(*-d),Q(*d),X,2,.29)
  qa,qb=Q(*a),Q(*b);ln(qa,qb,W,5)
  for q,h,s in [(qa,X,'A'),(qb,Y,'B')]:point(q,h);txt(q[0],q[1]-49,s,36,h)
  q=vec(a*p+b*(1-p))
  txt(1415,286,'혼합 상태' if i>=92 else '볼록결합' if i==89 else '준비 비율',38,M)
  txt(1415,426,'r = p A + (1 − p) B',56,W,1)
  ln((1100,597),(1730,597),Y,21);ln((1100,597),(1100+630*p,597),X,21);point((1100+630*p,597))
  txt(1200,693,'A   '+pct(p),44,X,1);txt(1630,693,'B   '+pct(1-p),44,Y,1)
  txt(1415,835,'|r| = '+num(np.linalg.norm(a*p+b*(1-p))),50,G,1)


def mat(x,y,values,colors=(Z,X,X,Z),size=1,swap=0):
 for j in [-1,1]:
  path([(x+j*263*size,y-135*size),(x+j*290*size,y-135*size),(x+j*290*size,y+135*size),(x+j*263*size,y+135*size)],M,5)
 for j,(s,h) in enumerate(zip(values,colors)):
  dx=2*(j%2)-1;dy=2*(j//2)-1
  if j in [1,2]:dx,dy=dx*(cos(pi*swap)+1.18*sin(pi*swap)),dy*(cos(pi*swap)-1.44*sin(pi*swap))
  txt(x+dx*141*size,y+dy*65*size,s,round((44 if len(s)>7 else 52)*size),h,1)
def matrix():
 az=.74+.13*sin(.51*T);view(az,.33)
 if i<=109:
  x=.6*(1-step(95))+(.6*step(100))
  if i in (98,99):x=.6*sin(tau*step(98))
  y=.4*(1-step(95))+.4*step(103)
  z=.4
  if i<=95 or i>=101:shell(1-step(95) if i<=95 else step(101))
  if i>=98:slice3(0,1,X,.095,3,.72)
  coord(i<=95 or i>=101)
  r=(x,y,z);p=Q(*r)
  for j,(l,h) in enumerate(zip(r,[X,Y,Z])):
   q=Q(*(np.eye(3)[j]*l))
   if l:ln(p,q,h,3,.83,False,True);dot(q,9,h)
  vec(r)
  txt(520,991,'r = ('+ ',   '.join(map(num,r))+')',46,G,1)
  if i==94:info('공 안의 한 점','(x, y, z)','|r| ≤ 1');return
  sw=step(106,.42,.91)*(1-step(107))
  h=step(106,.03,.34)*(1-step(107))
  m1='0' if i<100 else num(x/2)
  m2=m1
  if i>=103:
   m1='0.3 '+('+' if h>.5 else '−')+' '+num(y/2)+'i'
   m2='0.3 '+('−' if h>.5 else '+')+' '+num(y/2)+'i'
  if i>=107:m1,m2='0.3 − 0.2i','0.3 + 0.2i';sw=0
  if i in (108,109):
   txt(1410,251,'밀도행렬' if i==109 else '복소 에르미트 행렬',40,W)
   mat(1410,480,['1 + z','x − iy','x + iy','1 − z'])
   txt(1410,727,'ρ = ½ (I + r · σ)',47,G,1)
   txt(1410,852,'Tr(ρ) = 1      ρ ≥ 0',43,M,1)
   txt(1040,480,'½',60,W,1);return
  if i==95:txt(1410,285,'(x, y, z)  →  ρ',60,G,1)
  elif i<=98:txt(1410,285,'P(+) = 0.7      P(−) = 0.3',49,Z,1)
  elif i<=100:txt(1410,285,'비대각 성분',38,X)
  elif i<=105:txt(1410,285,'실수부        허수부',38,W)
  else:txt(1410,285,'켤레 복소수  →  전치' if i==106 else '에르미트 행렬',38,G)
  vals=['0.7' if i>=96 else '',m1,m2,'0.3' if i>=96 else '']
  if i==96:
   for j in range(2):
    v=f(.36*j,.61+.36*j);q=mix(Q(0,0,1-2*j),(1269+282*j,458+130*j),v)
    txt(*q,['0.7','0.3'][j],52,Z,1)
   vals[0]=vals[3]=''
  if i==98:vals[1]=vals[2]='?'
  if i==99:vals[1]=vals[2]='?'
  mat(1410,523,vals,[Z,X,Y if i>=103 else X,Z],swap=sw)
  if i==97:txt(1410,804,'0.7 + 0.3 = 1',55,G,1,a=f())
  if i==98:point(Q(-x,0,z),Y);txt(1410,798,'z = 0.4',48,G,1)
  if i in [99,100]:txt(1410,802,'x / 2 = '+num(x/2) if i==100 else 'x → ?',51,X,1)
  if i in [101,102,103,104,105]:
   txt(1410,769,'x / 2       ±       i y / 2',54,G,1)
   txt(1410,881,'복소켤레' if i==105 else '0.30       ±       '+num(y/2)+' i',42,M,0 if i==105 else 1)
   if i==104:
    for j in [-1,1]:
     cx=1410+j*141;cy=523-j*65;ln((cx-25,cy+35),(cx-25+123*f(),cy+35),G,4)
  if i>=106:txt(1410,805,'ρ† = ρ',68,G,1)
 elif i<=119:
  shell();coord()
  l=.8+.46*step(116)-.26*step(117)
  t=acos(.6)*(1-step(113))
  d=np.array([sin(t),0,cos(t)]) if i<=113 else np.array([.8,0,.6])
  if i==113:txt(485,982,'측정 기저에 맞춘 좌표',33,M)
  q=vec(l*d,Y if l>1 else G)
  if i<=113:
   txt(1410,277,'|r| = '+num(l),58,G,1)
   mat(1410,514,[num((1+l*cos(t))/2),num(l*sin(t)/2),num(l*sin(t)/2),num((1-l*cos(t))/2)])
   txt(1410,794,'U† ρ U' if i==113 else 'λ₊     λ₋' if i==112 else 'ρ ≥ 0  ?',55,W,1)
  else:
   a=tau*step(115);n=d*cos(a)+np.array([0,1,0])*sin(a)
   arrow(Q(*-n),Q(*n),W,4);foot=Q(*(n*l*cos(a)));ln(q,foot,M,3,dash=True);point(foot,G if l<=1 else Y)
   for j,sign in enumerate([1,-1]):
    v=(1+sign*l)/2;h=[X,Z][j] if 0<=v<=1 else Y
    txt(1415,275+j*124,['λ₊ = (1 + |r|) / 2 = ','λ₋ = (1 − |r|) / 2 = '][j]+num(v),49,h,1)
   if i<=116:gauge(l*cos(a),'측정 확률' if l<=1 else '허용 범위 초과')
   else:
    txt(1415,593,'양의 준정부호',38,M);txt(1415,716,'λ₋ ≥ 0   ⇔   |r| ≤ 1',58,G,1)
    txt(1415,856,'x² + y² + z² ≤ 1',55,X,1,a=step(118))
 elif i<=123:
  if i<123:
   for j,(name,v) in enumerate([('ρ',['0.7','0.2','0.2','0.3']),('Π',['0.5']*4),('ρ Π',['0.45','0.45','0.25','0.25'])]):
    x=352+j*610;txt(x,255,name,61,W,1);mat(x,467,v,[G,M,M,G] if j==2 else [Z,X,X,Z],.82)
   txt(657,467,'×',53,W,1);txt(1267,467,'=',53,W,1)
   if i==121:
    j=int(u>.47);y=467+(2*j-1)*53
    ln((164,y+35),(540,y+35),G,5);xx=962+(2*j-1)*116;ln((xx-75,370),(xx-75,564),G,5)
    txt(960,699,['0.7 × 0.5 + 0.2 × 0.5 = 0.45','0.2 × 0.5 + 0.3 × 0.5 = 0.25'][j],52,G,1)
   txt(960,863,'Tr(ρ Π) = 0.45 + 0.25 = 0.70' if i>120 else 'P(+) = Tr(ρ Π)',61,G,1,a=step(121,.68,1) if i>120 else 1)
  else:
   axes(O,R);q=(O[0]+.4*R,O[1]-.4*R);vec2=(q[0],O[1]);arrow(O,q);ln(q,vec2,M,4,dash=True);point(vec2,X)
   txt(1415,304,'Tr(ρ Π) = 0.70',60,W,1);txt(1415,453,'(1 + 0.4) / 2 = 0.70',52,X,1);gauge(.4)
 else:ending()
def ending():
 v=step(126,0,.36)-step(128,.5,.94)+step(130,0,.45)
 b=step(126,.42,.89)-step(128,0,.49)+step(130,.49,.98)
 view(.85*b,.32*b);shell(b);slice3(0,1,X,.14*v,4,v);coord(b>.28) if v>.1 else arrow(Q(0,0,-1),Q(0,0,1),Z)
 p=Q(.55*v,.35*b,.4);q=Q(0,0,.4)
 ln(p,q,M,3,dash=True);point(p)
 if i>=130:
  for j in range(9):
   t=tau*j/9+T*.28;w=Q(.77*cos(t)*v,.77*sin(t)*b,.4);ln(w,q,X,2,.42);dot(w,9,X)
 if i==127:
  mat(1410,510,['1 + z','x − iy','x + iy','1 − z']);txt(1030,510,'½',60,W,1);txt(1410,770,'ρ',73,G,1)
 elif i==132:
  txt(1420,307,'선분에서 블로흐 공까지',41,W);txt(1420,511,'P(+) = (1 + r · n) / 2',57,X,1);txt(1420,702,'= Tr(ρ Π)',64,G,1,a=f(.38,.7))
 else:
  txt(1415,335,'z = 0.4',66,Z,1);gauge(.4,'수직 방향의 확률')
