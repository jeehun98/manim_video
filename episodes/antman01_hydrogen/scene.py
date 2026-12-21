import sys,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera,ValueTracker
from pathlib import Path
W='eef6ff';G='ffd278';X='6cbcff';Y='5dddc7';Z='8dacf9';M='a1b4cc';D='344a65';B='080f1c'
cam=Camera(pixel_width=1080,pixel_height=1920)
buf=cam.pixel_array
c=cam.get_cairo_context(buf);c.identity_matrix();c.set_line_cap(1);c.set_line_join(1)
clock=ValueTracker()
cache=functools.lru_cache
@cache(None)
def rgb(h):return tuple(int(h[j:j+2],16)/255 for j in (0,2,4))
def ink(h,a=1):c.set_source_rgba(*rgb(h),a)
@cache(100)
def font(size,kind):return ImageFont.truetype('C:/Windows/Fonts/'+['malgunbd.ttf','cambria.ttc','segoeui.ttf','cambriai.ttf','malgun.ttf','cambria.ttc'][kind],size,index=1 if kind==5 else 0)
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

def box(x,y,w,h,col,a):
 c.rectangle(x-w/2,y-h/2,w,h);ink(col,a);c.fill()
def circle(o,r,h=G,w=4,a=1,start=0,end=tau):
 if r<=0 or a<=0:return
 c.new_path();c.arc(*o,r,start,end);ink(h,a);c.set_line_width(w);c.stroke()

# Portrait Manim Camera. Geometry is evaluated at the frame midpoint.
import av,json

here=Path(__file__).resolve().parent
root=here.parents[1]
work=root/'media/antman01'
work.mkdir(parents=True,exist_ok=True)
meta=json.loads((here/'timing.json').read_text(encoding='utf8'))
subs=meta['captions_ms']
C=-.16+.19j
R0=abs(1-C)
warm='ff9779';cyan='a6ebff';light='f6f0d8';slate='142439'
def p(a,b):return ease((clock.get_value()-a)/(b-a))
def htext(y,s,n=40,col=W,x=524,k=0,a=1):
 if a<=0:return
 g=glyph(s,n,k);width=g.get_width()
 assert x-width/2>10 and x+width/2<1068,(s,width)
 txt(x,y,s,n,col,k,a)
def eq(y,s,n=56,col=W,x=524,a=1):htext(y,s,n,col,x,5 if any(ch in s for ch in "∠∇") else 3,a)
def header(ch,title):
 x=80
 txt(x,121,ch,31,Y,2,left=True)
 width=font(31,2).getlength(ch)
 ln((x+width+36,121),(992,121),D,2)
 ln((x+width+36,121),(ler(x+width+36,992,clock.get_value()/179),121),Y,3)
 htext(226,title,min(65,int(902/font(100,0).getlength(title)*100)))

O=524
def grid(y,z):
 for x in range(84,968,55):ln((x,y),(x,z),D,1.3,.36)
 for j in range(y,z+1,55):ln((84,j),(964,j),D,1.3,.36)
def bracket(x1,x2,y,col,label='',a=1):
 ln((x1,y),(x2,y),col,3,a)
 for x in (x1,x2):ln((x,y-11),(x,y+11),col,3,a)
 if label:txt((x1+x2)/2,y+41,label,42,col,3,a)
def fraction(x,y,top,bot,w,col):
 txt(x,y-35,top,49,col,5);ln((x-w/2,y),(x+w/2,y),col,3);txt(x,y+34,bot,48,col,5)
def charge(x,y,sgn,r):
 col=G if sgn==1 else X
 dot((x,y),r*1.47,col,.1);dot((x,y),r,col)
 ln((x-r*.45,y),(x+r*.45,y),B,4)
 if sgn==1:ln((x,y-r*.45),(x,y+r*.45),B,4)
@cache(1)
def dust():
 # Orthographic projection of samples from the hydrogen 1s radial law
 rng=np.random.default_rng(87)
 z=rng.normal(size=(10200,3));z/=np.linalg.norm(z,axis=1)[:,None]
 z*=rng.gamma(3,.5,(len(z),1))
 img=Image.new('L',(1800,1800));d=ImageDraw.Draw(img)
 for (x,y,_),r in zip(z,rng.uniform(.9,3.3,len(z))):
  x=900+x*240;y=900+y*240
  d.ellipse((x-r,y-r,x+r,y+r),fill=int(220*exp(-.12*((x-900)**2+(y-900)**2)/57600)))
 return cairo.ImageSurface.create_for_data(bytearray(img.tobytes()),cairo.FORMAT_A8,1800,1800)
def atom(x,y,r,a=1,n=16):
 if a<=0:return
 c.save();c.translate(x,y);c.scale(r/240,r/240)
 g=cairo.RadialGradient(0,0,0,0,0,830)
 for j in range(21):
  g.add_color_stop_rgba(j/20,*rgb(X),a*.56*exp(-j*.285)*(1-j/20))
 c.set_source(g);c.paint()
 ink(cyan,a*.92);c.mask_surface(dust(),-900,-900);c.restore()
 circle((x,y),r,X,2,a*.7);dot((x,y),n+8,G,.16*a);dot((x,y),n,G,a)
def person(x,y,h,col,alpha):
 if alpha<.01:return
 c.save();c.translate(x,y);c.scale(h/820,h/820)
 # anatomical outline, mirrored about the spine
 pts=[(0,-820),(25,-815),(42,-794),(45,-766),(39,-743),(27,-723),(29,-703),(54,-691),(95,-679),(111,-663),(119,-638),(125,-584),(131,-557),(145,-519),(150,-457),(161,-430),(162,-405),(150,-379),(142,-380),(145,-415),(135,-397),(130,-401),(134,-438),(112,-491),(103,-524),(94,-548),(77,-603),(69,-568),(60,-522),(73,-468),(79,-430),(76,-372),(65,-292),(66,-254),(75,-207),(74,-164),(62,-105),(60,-55),(68,-31),(90,-13),(90,-2),(38,-2),(31,-22),(32,-49),(21,-134),(21,-217),(15,-274),(2,-394),(0,-399)]
 outline=pts+[(-u,v) for u,v in pts[-2::-1]]
 path(outline,col,2,alpha*.14,True);path(outline,col,2.6,alpha)
 c.new_path()
 for u,v in outline:c.line_to(u,v)
 c.clip()
 for j in range(42):
  for i in range(-8,9):
   dot((i*20+10*(j%2),-j*20),2.6,col,alpha*.68)
 c.restore()
def intro(t):
 header('01    /    SCALE' if t<16.35 else '02    /    HYDROGEN',
  '우리 몸을 줄일 수 있을까?' if t<4.3 else '원자핵은 얼마나 작을까?' if t<9.65 else '전자구름을 줄인다면?' if t<16.35 else '수소 원자의 두 입자' if t<21 else '가까워질수록 낮아지는 에너지' if t<28.2 else '왜 핵으로 떨어지지 않을까?')
 grid(403,1283)
 q=p(3.55,5.45);u=p(.46,3.55)
 if q<1:
  for j in range(3): person(O,1250,800*(.65**j),M,(1-q)*u*.22)
  h=800*(1-.76*u)
  person(O,1250,h,Y,1-q)
  ln((152,1250),(895,1250),M,2,1-q)
  bracket(245,803,1352,Y,'',1-q)
  htext(1420,'원자의 크기도 함께 줄인다면',41,light,a=1-q)
 if t<16.35:
  v=p(10.45,15.7);r=(12+145*q)*(1-.57*v)
  yy=ler(1100,830,q)
  atom(O,yy,r,q,14)
  txt(O,364,'수소 원자',39,M,0,p(5,6))
  if t<9.65:
   a=p(5.4,6.7);ln((O+12,yy-12),(686,645),G,2,a);txt(757,611,'원자핵',39,G,0,a)
   circle((O,yy),102-71*p(5.4,8.6),G,3,a)
   txt(330,1100,'전자구름',39,cyan,0,a);txt(O,1340,'원자 반지름의 약 10만 분의 1',45,light,0,p(6.45,8))
   txt(O,1435,'핵은 알아보기 쉽게 확대해 표시',33,M,0,p(7,8.4))
  else:
   circle((O,830),157,M,2,.45)
   for s in [-1,1]:arrow((O+s*(r+180),830),(O+s*(r+36),830),Y)
   bracket(O,O+r,1160,G,'r');htext(1390,'핵과 전자 사이의 거리',46,cyan)
  return
 d=325-137*p(23.2,28)
 a=1-p(16.35,19)
 atom(O,800,67,a,0)
 x=O-d*p(16.4,18);z=O+d*p(17.6,19.8)
 charge(x,800,1,39)
 if t>17.65:charge(z,800,-1,32*p(17.65,18.45))
 txt(x,681,'양성자',40,G,0,p(16.6,18.1));txt(z,681,'전자',40,X,0,p(18.35,19.75))
 bracket(x,z,955,M,'r',p(18,20))
 if t>21:
  l=(65+30*p(23,28))*p(21,22.6)
  arrow((x+54,800),(x+54+l,800),G);arrow((z-49,800),(z-49-l,800),X)
  txt(O,554,'전기적 인력',44,light,0,p(21,22))
  eq(1150,'V(r)  =  − C / r',60,Y,a=p(23,24))
  ln((279,1222),(279,1430),D,3)
  ln((279,1222),(798,1222),M,2)
  txt(237,1222,'0',33,M,1)
  box(528,1222+16500/d,116,33000/d,Y,.8*p(23,24))
  txt(760,1360,'위치에너지',35,Y,0,p(24,25))
  txt(O,680,'?',92,light,1,p(28.3,29.6))
  circle((z,800),45+37*p(29,31.6),X,3,p(29,30)*(1-p(31,31.9)))
 else:
  htext(1350,'양성자 하나와 전자 하나',43,light,a=p(19,20.5))
U=np.linspace(-440,440,561)
def line(y,vals,col,w=5,a=1,fill=0):
 if a<=0:return
 pts=list(zip(U+O,y-vals))
 if fill:path([(84,y)]+pts+[(964,y)],col,1,a*fill,True)
 path(pts,col,w,a)
def axis(y):
 ln((84,y),(964,y),M,2,.72)
 ln((O,y-16),(O,y+16),M,2)
def plane(t):
 header('03    /    DE BROGLIE','전자의 파동성' if t<36 else '운동량이 커지면' if t<40.45 else '한 가지 운동량' if t<48.6 else '어디서 발견될까?' if t<55.5 else '가운데에 모으려면?')
 grid(435,820);grid(985,1370)
 u=p(36.9,40.25);lam=242-121*u
 phase=2.2*(min(t,41)-32)+(tau*4-19.8)*p(41,48)
 a=p(32.2,34.9)
 axis(627)
 values=np.cos(tau*U/lam-phase)
 line(627,122*values,X,6,a)
 if t<36:
  charge(220+600*p(32,35.7),627,-1,31*(1-.96*p(33,35.8)))
  htext(1127,'전자 하나를 파동으로 표현하면',43,light)
  eq(1285,'ψ (x)',82,X,a=a)
 elif t<44.55:
  eq(355,'p  =  h / λ',61,light)
  start=O+lam*(phase/tau-2)
  bracket(start,start+lam,847,G,'λ')
  for x in (start,start+lam):ln((x,505),(x,847),G,2,.7,dash=True);point((x,505),G,7)
  for j,(lab,v,col) in enumerate([('운동량',242/lam,Y),('파장',lam/242,G)]):
   y=1100+184*j
   txt(208,y,lab,41,col);ln((350,y),(350+215*v,y),col,13)
   txt(867,y,f'× {v:.2f}',40,W,1)
 else:
  txt(O,360,'파동함수의 실수부',37,X)
  for s in [-1,1]:ln((84,627+s*122),(964,627+s*122),X,2,.7,dash=True)
  ax=p(48.5,50.2)
  axis(1300)
  txt(O,920,'확률밀도   |ψ|²',43,Y,0,ax)
  line(1300,145+0*U,Y,6,ax,.16)
  x=100+844*p(48.9,54.6)
  ln((x,478),(x,1344),G,2,ax*(1-p(54.7,55.4)),True)
  if 48.9<t<55.4:
   point((x,627-122*cos(tau*(x-O)/lam-phase)),G,9);point((x,1155),G,9)
  if t<55.5:htext(1440,'모든 위치에서 같은 높이',41,light,a=p(51.3,53))
  else:
   box(O,1175,155,383,G,.09)
   for s in [-1,1]:arrow((O+s*(360-112*p(55.5,59.4)),1098),(O+s*89,1098),G)
   htext(1440,'이 부근에서만 높아지려면?',43,G)
def packet(t):
 header('04    /    SUPERPOSITION','파동을 겹쳐 보면' if t<66 else '중앙에서는 보강' if t<69 else '멀어질수록 상쇄' if t<75.2 else '파동 묶음' if t<79 else '폭을 절반으로 줄이려면?' if t<86.4 else '파수의 차이를 벌리면')
 grid(444,829);grid(1008,1393)
 axis(637);axis(1200)
 # rms momentum width maps to inverse position width. Envelope shown at unit peak.
 spread=p(60,65.55)
 ratio=1+p(87.4,92.25)
 sx=126/ratio
 env=np.exp(-.25*(U*spread/sx)**2)
 k=tau/121
 pos=330*p(67,73.8)*(1-p(75.2,78.6))+165*p(79,85.95)
 col=[Z,X,cyan,W,Y,'91e9bc',G]
 for j in range(-3,4):
  omega=k+j*.6*spread/(2*sx)
  line(637,134*np.cos(omega*U),col[j+3],3.4,.82)
 htext(335,'서로 다른 파장의 성분들' if t<86.4 else '파수 분포',41,cyan)
 if t>86.4:
  for j in range(-3,4):
   x=O+j*56*ratio
   ln((x,429),(x,429-41*exp(-j*j/5)),col[j+3],5)
   dot((x,429-41*exp(-j*j/5)),6,col[j+3])
 if t<79:
  htext(925,'파동의 합',42,light,a=p(63,65))
 else:
  htext(925,'목표 폭' if t<87.4 else '파동 묶음의 폭',39,light)
  for s in [-1,1]:
   ln((O+s*63,1008),(O+s*63,1393),G,2,.76,True)
   arrow((O+s*(223-55*p(79,81.9)),1039),(O+s*79,1039),G,4)
 line(1200,149*env*np.cos(k*U),Y,5,p(63,65.7),.15)
 for s in [-1,1]:line(1200,149*s*env,G,3,p(64,66)*.88)
 if t<92.85:
  pos=pos/ratio
  x=O+pos
  ln((x,462),(x,1372),G,2,.7,True)
  for j in range(-3,4):
   omega=k+j*.6*spread/(2*sx)
   dot((x,637-134*cos(omega*pos)),7,col[j+3])
  point((x,1200-149*cos(k*pos)*exp(-.25*(pos*spread/sx)**2)),G,8)
 if t<86.4:htext(1450,'마루가 일치하는 곳' if t<69 else '진폭이 작아지는 곳' if t<75.2 else '중앙에 집중된 파동' if t<79 else '더 가까이에서 상쇄되어야 한다',39,G,a=p(60,61))
 else:bracket(O-sx,O+sx,1422,Y,'2 Δx')
def bell(y,s,h,col,old=None):
 axis(y)
 if old:line(y,h*s/old*np.exp(-.5*(U/old)**2),M,3,.65)
 line(y,h*np.exp(-.5*(U/s)**2),col,6,1,.17)
 bracket(O-s,O+s,y+40,col)
def uncertainty(t):
 header('05    /    UNCERTAINTY','파수와 운동량' if t<95.75 else '위치를 좁힐수록' if t<101.85 else '하이젠베르크의 불확정성 원리')
 grid(450,780);grid(1040,1370)
 u=p(96.4,101.5);r=2-p(93.25,95.6)+u
 htext(365,'운동량 분포',41,X);htext(947,'위치 분포',41,Y)
 bell(741,80*r,253/r,X,80)
 bell(1317,162/r,124*r,Y,162)
 if t<95.75:
  eq(852,'p  =  h × (1 / λ)',54,light)
  txt(870,842,'파수',32,G)
  ln((717,863),(819,844),G,2)
 else:
  eq(852,'Δp   ×  '+f'{r:.2f}',49,X)
  eq(1422,'Δx   ×  '+f'{1/r:.2f}',49,Y)
 if t>=101.85:
  box(O,861,700,112,B,1)
  txt(O,858,'Δx Δp  ≥  ℏ / 2',61,G,5,p(101.85,103.4))
  bracket(O-160,O+160,781,G,a=p(103.4,104.8))
  bracket(O-81,O+81,1357,G,a=p(104.8,106.1))
def scale(t):
 header('06    /    HYDROGEN','다시 수소 원자로' if t<110.1 else '전자구름을 절반으로 줄이면' if t<116.2 else '운동에너지는 네 배' if t<120.6 else '위치에너지의 크기는 두 배')
 grid(362,967)
 r=1-.5*p(111.1,114.9)
 circle((O,650),152,M,2,.54)
 atom(O,650,r*152)
 bracket(O,O+r*152,870,G,'r' if r==1 else 'r / 2' if r==.5 else '')
 for s in [-1,1]:arrow((O+s*(152*r+174),650),(O+s*(152*r+40),650),Y,5)
 if t<116.2:
  htext(1054,'운동량 분포',38,X)
  bell(1377,78/r,218*r,X,78)
  eq(1477,'Δp   ×  '+f'{1/r:.2f}',45,X)
 else:
  txt(O,1055,'T  =  ⟨p²⟩ / 2m',56,light,5)
  for j,(label,col,amt,beg) in enumerate([('운동에너지',X,4,117.8),('위치에너지 크기',Y,2,121.3)]):
   y=1210+155*j
   a=p(beg-1.6,beg-.6);v=1+(amt-1)*p(beg,beg+2.1)
   txt(225,y,label,36,col,0,a)
   for h in range(amt):
    b=clamp(v-h)
    if b:box(400+50*b+109*h,y,100*b,39,col,a)
   txt(918,y,'× '+f'{v:.1f}',41,W,1,a)
  htext(1482,'각각 압축 전을 1로 비교',32,M,a=p(119,120))
def graph(t):
 header('07    /    ENERGY','두 에너지를 더하면' if t<131.5 else '원자가 작아지면' if t<137.15 else '다시 높아지는 전체 에너지' if t<144.5 else '에너지가 가장 낮은 크기' if t<153.95 else '수소의 보어 반지름')
 # q = r/a0, energy in Rydbergs
 q=3.42-2.42*p(131.62,137.65)-.57*p(138,143.4)+.57*p(145.2,149.4)
 x=lambda v:124+226*v
 y=lambda v:818-100*v
 f=lambda v:1/v**2-2/v
 grid(442,1212)
 ln((124,427),(124,1226),M,3);arrow((99,818),(971,818),M,3)
 txt(85,800,'0',32,M,1);txt(964,867,'r',46,W,3)
 for j,(name,col,tm) in enumerate([('운동',X,124.8),('위치',Y,126.6),('전체',G,128.4)]):
  xx=235+288*j
  ln((xx-97,353),(xx-47,353),col,6,p(tm,tm+.55));txt(xx+39,353,name,38,col,0,p(tm,tm+.55))
 c.save();c.rectangle(125,426,835,802);c.clip()
 vs=np.linspace(.25,3.63,501)
 for z,col,tm in [(1/vs**2,X,125),(-2/vs,Y,126.65),(f(vs),G,128.35)]:
  n=max(2,int(len(vs)*p(tm,tm+2.62)))
  path(list(zip(x(vs[:n]),y(z[:n]))),col,7 if col==G else 5,1 if col==G else 1-.66*p(144.5,146))
 c.restore()
 if t>130.2:
  xx=x(q)
  ln((xx,451),(xx,1205),M,2,.8,True)
  for v,col in [(1/q**2,X),(-2/q,Y),(f(q),G)]:
   if 440<y(v)<1218 and (col==G or t<145):point((xx,y(v)),col,13 if col==G else 8)
  if t>=144.5:
   a=p(146,149.3)
   ln((219,918),(481,918),G,3,a);txt(262,1024,'최솟점',37,G,0,a)
   txt(350,770,'a₀',47,G,5,a)
   bracket(124,350,704,G,a=p(153.9,155.4))
   ln((350,704),(350,902),G,2,p(155.4,156.8),True)
 if t<131.5:
  eq(1363,'E(r)  =',57,light,267)
  fraction(475,1363,'A','r²',103,X);txt(611,1363,'−',56,W,5);fraction(743,1363,'B','r',103,Y)
  txt(O,1481,'A, B  >  0',36,M,3)
 else:
  atom(286,1364,18+17*q,1,8)
  if t<144.5:
   eq(1337,'r  =  '+f'{q:.2f}'+' a₀',47,W,694)
   txt(694,1435,'전체 에너지 감소' if t<137.65 else '전체 에너지 증가',39,G)
  elif t<150.8:
   txt(674,1328,'수소 바닥상태의 모양',38,M)
   eq(1427,'E′(r)  =  0',58,G,674,p(147,148.9))
  else:
   txt(672,1328,'보어 반지름',39,M)
   txt(672,1420,'a₀  ≈  0.053 nm',59,G,5,p(150.8,151.8))
def end(t):
 header('08    /    COMPRESSION','더 작게 가두면?' if t<164.3 else '압축에 필요한 에너지' if t<170.701 else '원자를 줄이기 어려운 이유')
 u=p(158.05,159.6);v=p(160,164.15);back=p(173.2,176.9)
 r=1-.58*v+.58*back
 grid(400,1005)
 x=ler(286,O,u)+152*back
 yy=ler(1364,689,u)
 atom(x,yy,(35+106*u)*r,1,8+8*u)
 if t<159.6:return
 circle((x,yy),141,M,2,.6)
 for s in [-1,1]:arrow((x+s*(141*r+133),yy),(x+s*(141*r+31),yy),G,5)
 bracket(x,x+141*r,915,G,'r')
 if t<164.3:
  eq(1215,'r  <  a₀' if t>160 else 'r  =  a₀',71,light)
  htext(1375,'전자구름을 더 좁게',43,Y)
 elif t<170.701:
  w=1+1.38*p(164.5,167.95)
  txt(O,1094,'운동량 분포',38,X);bell(1360,66*w,210/w,X,66)
  txt(O,1475,'운동에너지 증가',42,G,0,p(168.1,169.8))
 else:
  person(248,977,555,Y,back)
  htext(1136,'위치 분포가 좁아지면',42,Y)
  htext(1260,'운동량의 퍼짐이 커지고',42,X,a=p(171.3,172.4))
  htext(1398,'압축에 에너지가 필요하다',50,G,a=p(173,174.8))
def draw(t):
 ink(B);c.paint()
 if t<31.9:intro(t)
 elif t<59.65:plane(t)
 elif t<92.85:packet(t)
 elif t<107.85:uncertainty(t)
 elif t<124.8:scale(t)
 elif t<158.05:graph(t)
 else:end(t)
def frame(t):
 clock.set_value(t)
 for cut in [4.3,16.35,31.9,44.55,59.65,92.85,107.85,116.2,124.8,158.05,164.3,170.701]:
  if cut<=t<cut+.32:
   clock.set_value(cut-.001);draw(cut-.001);clock.set_value(t)
   c.push_group();draw(t);c.pop_group_to_source();c.paint_with_alpha(p(cut,cut+.32))
   break
 else:draw(t)
 ln((85,1543),(959,1543),D,2)
 for a,b,s in subs:
  if a<=round(t*1000,4)<b:
   lines=s.splitlines()
   for j,l in enumerate(lines):htext(1662+(j-(len(lines)-1)/2)*68,l,48,W,502)
   break
 c.get_target().flush()
def check(times):
 im=Image.new('RGB',(4*279,496*ceil(len(times)/4)))
 for j,t in enumerate(times):
  frame(t)
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((279,496)),(279*(j%4),496*(j//4)))
 im.save(work/'preview.jpg',quality=95)
class HydrogenShort:
 def render(self):
  import runpy
  runpy.run_path(str(here/'prepare.py'),run_name='__main__')
  silent=work/'silent.mp4'
  with av.open(str(silent),'w') as dst:
   st=dst.add_stream('h264_nvenc',rate=30)
   st.width=1080;st.height=1920;st.pix_fmt='yuv420p'
   st.options={'preset':'p5','rc':'vbr','cq':'15','b':'0','bf':'0'}
   st.codec_context.max_b_frames=0
   conv=av.video.reformatter.VideoReformatter()
   for index in range(5370):
    frame((index+.5)/30)
    pic=conv.reformat(av.VideoFrame.from_numpy_buffer(buf,format='bgra'),format='yuv420p')
    pic.pts=index
    for packet in st.encode(pic):dst.mux(packet)
    if index%900==0:print(index,flush=True)
   for packet in st.encode():dst.mux(packet)
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(root/'exports/엔트맨_크기.mp3'),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(root/'exports/antman01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([1.5,7,14,29,38,53,65.5,73,85,92,106,115,124,130,136,143,153,162,169,178])
 else:HydrogenShort().render()




