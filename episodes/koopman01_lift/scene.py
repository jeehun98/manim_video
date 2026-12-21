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
work=root/'media/koopman01'
work.mkdir(parents=True,exist_ok=True)
meta=json.loads((here/'timing.json').read_text(encoding='utf8'))
subs=meta['captions_ms']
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
 ln((x+width+36,121),(ler(x+width+36,992,clock.get_value()/179.95),121),Y,3)
 htext(226,title,min(65,int(902/font(100,0).getlength(title)*100)))

O=524
def grid(y,z):
 for x in range(84,968,55):ln((x,y),(x,z),D,1.3,.36)
 for j in range(y,z+1,55):ln((84,j),(964,j),D,1.3,.36)
from scipy.linalg import expm
K=np.array([[-1.,0,0],[0,-3,1],[0,0,-2]])
seed=np.array([[1.55,-1.43],[-1.4,-.85],[-1.,1.35],[.8,1.5]])
def base(s):
 a,b=seed.T
 return np.stack([a*exp(-s),b*exp(-3*s)+a*a*(exp(-2*s)-exp(-3*s))],axis=1)
def lifted(s):
 return (expm(s*K)@np.column_stack([seed,seed[:,0]**2]).T).T
def formulas(y,string,n=55,col=light,x=O,a=1):
 htext(y,string,n,col,x,5,a)
def panel(x,y,w,h,col,a=1):
 box(x,y,w,h,col,a*.075)
 path([(x-w/2,y-h/2),(x-w/2,y+h/2),(x+w/2,y+h/2),(x+w/2,y-h/2),(x-w/2,y-h/2)],col,2,.68*a)
def tag(x,y,col,s,a=1):
 dot((x,y),9,col,a);txt(x+23,y,s,36,col,0,a,True)
def geom(t,preview=False,final=False):
 # Orthographic camera in world coordinates. Positive z projects straight above its foot.
 if preview:
  header('01    /    LIFTING','좌표를 하나 더 붙이면?')
  tilt=p(6.15,9.45);lift=p(8,12.6);az=.42*tilt
  s=0;drop=0;top=0
 elif final:
  header('06    /    OBSERVABLES','어떤 관측함수를 고를까?')
  tilt=.95;lift=1;az=.38-.6*p(171.6,179.95)
  s=1.15*p(172.5,178.8);drop=p(175.25,178);top=0
 else:
  header('03    /    LIFTING' if t<96.4 else '04    /    PROJECTION',
         '평면 위의 네 점' if t<88.3 else '제곱한 만큼 올리면' if t<93.2 else '점들이 만드는 곡면' if t<96.4 else
         '세 좌표로 계산한 운동' if t<99.6 else '높이만 지우면' if t<103.2 else '두 궤적이 겹친다' if t<107.2 else '비선형성은 어디에 있을까?')
  top=p(102.35,105.9)*(1-p(108.05,111.25))
  tilt=p(85.3,88.85)*(1-top)
  az=tilt*(-.38+.78*p(87.8,96.33)-.18*p(96.4,102.4)+.15*p(108,114))
  lift=p(88.3,92.9)*(1-p(107.5,108.25))+p(109.45,113.35)
  s=1.28*p(96.5,100.25)*(1-p(107.5,108.25))
  drop=p(99.7,102.55)*(1-p(107.5,108.25))
 ang=tilt*1.06
 size=223-47*tilt;cy=850+211*tilt
 ca,sa,ct,st=cos(az),sin(az),cos(ang),sin(ang)
 def P(x,y,z=0):return (O+size*(ca*x-sa*y),cy-size*(ct*(sa*x+ca*y)+st*z))
 def Q(u,v):return P(u,v,lift*u*u)
 r=1.7
 mesh=np.linspace(-r,r,17)
 outline=[P(-r,-r),P(r,-r),P(r,r),P(-r,r)]
 path(outline,'142d43',1,.45,True)
 for u in mesh:
  ln(P(-r,u),P(r,u),D,1.8,.72)
  ln(P(u,-r),P(u,r),D,1.8,.72)
 for u,v in [(1,0),(0,1)]:
  ln(P(-r*u,-r*v),P(r*u,r*v),M,2.8,.68)
  txt(*P(1.91*u,1.91*v),'x₁' if u else 'x₂',38,M,5)
 if tilt>.01:
  ln(P(0,0),P(0,0,3.45),G,2.5,tilt*.74)
  txt(*P(0,0,3.77),'z₃',42,G,5,tilt)
 skin=lift*tilt
 if skin>.001:
  for i in range(32):
   l=-r+2*r*i/32;h=l+2*r/32
   path([Q(l,-r),Q(l,r),Q(h,r),Q(h,-r)],X,1,skin*(.07+.095*abs(l)),True)
  for u in mesh:
   ln(Q(u,-r),Q(u,r),X,2.1,skin*.61)
  for v in mesh:
   path([Q(u,v) for u in np.linspace(-r,r,65)],cyan,3.3 if abs(v)==r else 1.8,skin*(.85 if abs(v)==r else .51))
  for i in [-r,r]:ln(Q(i,-r),Q(i,r),cyan,3.3,skin)
 # Colored histories are computed separately. Each gold sample falls vertically onto the base.
 if s>.0001:
  n=max(3,int(100*s))
  past=np.linspace(0,s,n)
  high=[lifted(j) for j in past];low=[base(j) for j in past]
  for idx in [3,2,1,0]:
   floor=[P(*v[idx]) for v in low]
   roof=[P(*v[idx]) for v in high]
   width=8 if idx==0 else 5
   path(floor,Y,width+6,.96)
   path(roof,G,width,skin*.93)
   if drop>0:
    for j in range(0,n,max(1,n//7)):
     ln(roof[j],mix(roof[j],floor[j],drop),light,2,skin*.68,True)
    shadow=[mix(x,y,drop) for x,y in zip(roof,floor)]
    path(shadow,light,5,1,False,True)
    if idx==0 and top<.85:
     for j in [0,n//6,n//3]:
      xx,yy=shadow[j]
      if yy-roof[j][1]>28:
       path([(xx-9,yy-16),(xx,yy),(xx+9,yy-16)],G,4,skin)
   circle(floor[0],9,Y,3)
   circle(roof[0],9,G,3,skin)
 now=lifted(s)
 for j in [3,2,1,0]:
  x,y,z=now[j];hi=P(x,y,z*lift);foot=P(*base(s)[j])
  ln(foot,hi,G if j==0 else M,4.5 if j==0 else 3,skin,True)
  point(foot,Y,15 if j==0 else 10)
  if skin>.04:
   if j==0:circle(hi,25,G,2.5,skin)
   point(hi,G,14 if j==0 else 10)
   if drop>0:dot(mix(hi,foot,drop),6,light)
 if preview or t<96.4 or (t>=107.2 and not final):
  formulas(354,'(x₁, x₂)    →    (x₁, x₂, x₁²)',51,G)
  if t>=107.2 and not preview:
   htext(1345,'제곱은 좌표를 만들 때 한 번',44,G)
   htext(1436,'그 뒤의 시간 발전은 선형',42,light,a=p(111,112.55))
  else:
   tag(183,1349,Y,'원래 위치');tag(583,1349,G,'추가한 높이',lift)
   formulas(1445,'x₁ = 1.55    →    z₃ ≈ 2.40',46,light,a=p(91,93) if not preview else lift)
 else:
  formulas(350,'z(t) = exp(tK) z(0)',51,G)
  if final:
   htext(1342,'관측함수의 선택',45,G)
   htext(1436,'유한차원에서의 표현과 근사',43,light,a=p(174,176))
  else:
   tag(140,1343,Y,'2차원에서 직접 계산')
   tag(559,1343,light if top>.75 else G,'투영한 결과' if top>.75 else '3차원에서 계산')
   htext(1441,'점선은 평면에 투영한 궤적',38,light,a=drop)
   if top>.7:circle(P(*base(s)[0]),27+10*p(105.4,107.2),light,3,top)

def deriv(x,y,name,col,n=58,a=1):
 txt(x,y,name,n,col,5,a)
 dot((x-n*.1,y-n*.47),n*.056,col,a)
def square(x,y,n=60,a=1):
 txt(x-6,y,'x₁',n,G,5,a)
 txt(x+n*.48,y-n*.32,'2',round(n*.62),G,1,a)
def mat(x,y,rows,d=105,dy=91,n=53,a=1,colors=None,draw=True):
 w=len(rows[0])*d/2;h=len(rows)*dy/2
 for i in [-1,1]:
  xx=x+i*w
  path([(xx-i*16,y-h),(xx,y-h),(xx,y+h),(xx-i*16,y+h)],M,3,a)
 if draw:
  for j,row in enumerate(rows):
   for i,value in enumerate(row):
    col=(colors[j] if colors else light) if value!='0' else M
    txt(x+(i-(len(row)-1)/2)*d,y+(j-(len(rows)-1)/2)*dy,value,n,col,5,a)
def field(t):
 nonlinear=t<6.15 or t>=28.45
 header('01    /    DYNAMICS','비선형 운동을 선형으로?' if t<6.15 else '두 변수의 선형결합' if t<20.35 else '행렬로 계산하는 미래' if t<28.45 else '제곱항을 하나 더하면')
 q=1 if t<6.15 else p(28.65,31.8)
 y=818;scale=187
 def xy(x,v):return O+scale*x,y-scale*v
 grid(485,1145)
 ln(xy(-2,0),xy(2,0),M,2,.55)
 ln(xy(0,-1.75),xy(0,1.75),M,2,.55)
 for i in range(-5,6):
  for j in range(-4,5):
   x=i*.4;v=j*.4
   dx=-x;dv=-3*v+q*x*x
   m=hypot(dx,dv)
   if not m:continue
   tail=xy(x,v)
   angle=atan2(-dv,dx);length=26+10*min(2,m)
   end=(tail[0]+length*cos(angle),tail[1]+length*sin(angle))
   ln(tail,end,M,2.4,.5)
   path([(end[0]-10*cos(angle+h),end[1]-10*sin(angle+h)) for h in [-.44,0,.44]]+[end],M,1,.7,True)
 s=1.42*(p(.1,6) if t<6.15 else p(14.6,20.5) if t<20.5 else p(21,28.45) if t<28.45 else p(28.45,33))
 for j,(x,b) in enumerate(seed):
  def curve(u,l):return xy(x*exp(-u),b*exp(-3*u)+l*x*x*(exp(-2*u)-exp(-3*u)))
  if q:path([curve(u,0) for u in np.linspace(0,1.45,61)],M,3,.6,False,True)
  path([curve(u,q) for u in np.linspace(0,s,60)],Y,6)
  circle(curve(0,q),7,Y,2)
  point(curve(s,q),G if q>.5 else Y,12)
 if 20.35<=t<28.45:
  formulas(358,'ẋ  =  A x',63,light)
  txt(185,1342,'A  =',57,W,5)
  mat(411,1342,[['−1','0'],['0','−3']],99,87,48,p(20.35,22.2))
  txt(768,1342,'x(t) =',46,Y,5,p(23.5,24.5))
  txt(757,1438,'exp(tA) x(0)',50,Y,5,p(24,25.8))
 else:
  deriv(202,364,'x₁',X);txt(333,364,'= −x₁',54,X,5)
  deriv(562,364,'x₂',Y);txt(704,364,'= −3x₂',54,Y,5)
  txt(830,364,'+',49,G,5,q);square(922,364,55,q)
  if t<6.15:
   tag(224,1290,Y,'비선형 운동')
   tag(616,1290,M,'선형 운동')
   htext(1424,'같은 출발점, 다른 궤적',46,light,a=p(1.45,3.6))
  elif t<28.45:
   htext(1280,'상수 계수',41,M)
   formulas(1408,'−1,   −3',62,light,a=p(16,18.8))
  else:
   formulas(1248,'x₂ = 0',42,M,a=p(30,31))
   formulas(1350,'x₁  :  1   →   2',51,X,a=p(31,32.2))
   formulas(1446,'x₁² :  1   →   4',51,G,a=p(32.25,34.8))
def lift_algebra(t):
 header('02    /    NEW COORDINATE','제곱항에 이름을 붙이면' if t<42.15 else '두 번째 식도 선형결합' if t<47.1 else '새 좌표의 변화율은?' if t<51.5 else '연쇄법칙을 적용하면' if t<60.05 else '세 식이 모두 완성된다')
 v=p(38,40.1);u=p(40.13,41.97)
 for j,col in enumerate([X,Y,G]):
  y=451+j*188
  a=1 if j<2 else p(47.1,48.6)
  deriv(278,y,['x₁','x₂','z₃'][j],col,68,a)
  txt(386,y,'=',62,W,5,a)
  if j<2:txt(528,y,['−x₁','−3x₂'][j],65,col,5)
  if j==1:
   txt(679,y,'+',57,light,5)
   square(791,y,68,1-u)
  if j==2:
   txt(478,y,'?',63,G,1,a*(1-p(57.9,59.2)))
   txt(525,y,'−2z₃',65,G,5,p(58.3,59.9))
 ln((113,934),(933,934),D,2)
 if t<51.5:
  panel(O,1168,544,190,G,v)
  square(*mix((791,639),(631,1168),v),68,v)
  txt(515,1168,'=',65,light,5,v);txt(393,1168,'z₃',70,G,5,v)
  txt(*mix((393,1168),(791,639),u),'z₃',69,G,5,u)
  htext(1405,'기존 두 좌표에 높이 하나를 추가',39,M,a=p(42.15,45))
 else:
  txt(791,639,'z₃',69,G,5)
  deriv(245,1059,'z₃',G,58);txt(343,1059,'=',53,W,5)
  txt(485,1059,'2x₁',61,light,5)
  deriv(595,1059,'x₁',X,60,p(51.6,53))
  txt(343,1189,'=',53,W,5,p(53,54));txt(485,1189,'2x₁',61,light,5,p(53,54))
  q=p(53.2,55.1)
  txt(*mix((528,451),(667,1189),q),'(−x₁)',60,X,5,q)
  txt(343,1325,'=',53,W,5,p(55,56))
  txt(450,1325,'−2',61,light,5,p(55,56.1));square(555,1325,65,p(56,57.6))
  txt(718,1325,'= −2z₃',60,G,5,p(57.6,58.8))
  ln((433,884),(621,884),G,4,p(60.1,62))
  htext(1463,'추가할 항이 더 없다',38,G,a=p(61.1,63.6))
def assembly(t):
 header('02    /    LINEAR SYSTEM','계수를 모아 행렬로' if t<70.6 else '세 좌표의 선형 미분방정식' if t<78 else '한 차원 더, 한결 단순한 식')
 colors=[X,Y,G];names=['x₁','x₂','z₃']
 entries=[['−1','0','0'],['0','−3','1'],['0','0','−2']]
 u=p(65.25,70.21)
 for i in range(3):
  for j in range(3):
   a,b=387+199*i,535+143*j
   if j==0:txt(a,397,names[i],55,colors[i],5)
   if i==0:
    deriv(157,b,names[j],colors[j],55)
    txt(246,b,'│',37,D,5)
   val=entries[j][i]
   txt(a,b,val,57,colors[j] if val!='0' else M,5,(.5 if val=='0' else 1)*(1-.92*p(66.3,66.8)*(1-p(68.8,69.9))))
   m=p(66.3,69.99)
   txt(*mix((a,b),(419+i*114,1085+105*j),m),val,54,colors[j] if val!='0' else M,5,clamp(m*8))
 ln((90,458),(950,458),D,2)
 for j in range(3):deriv(143,1085+j*105,names[j],colors[j],55,u)
 mat(143,1190,[['']]*3,110,105,55,u,draw=False)
 txt(260,1190,'=',58,W,5,u)
 mat(533,1190,entries,114,105,55,u,draw=False)
 mat(846,1190,[[s] for s in names],110,105,55,u,colors)
 if t>70.6:
  v=p(70.65,73)
  panel(533,1190,360,334,G,v*.8)
  txt(533,978,'K',51,G,3,v)
  formulas(1447,'ż  =  K z',64,light,a=p(73,76.8))
  if t>=78:
   a=p(78,79.65)
   box(O,636,957,607,B,a)
   htext(441,'원래 좌표',39,M,271,a=a)
   htext(441,'확장한 좌표',39,M,764,a=a)
   mat(271,670,[['x₁'],['x₂']],120,115,61,a,colors)
   mat(764,670,[[s] for s in names],120,115,61,a,colors)
   if a>.01:arrow((414,670),(414+210*a,670),G,5)
   formulas(828,'z₃ = x₁²',52,G,488,p(79.8,81.7))
def evolution(t):
 header('05    /    KOOPMAN','쿠프만 연산자' if t<119.1 else '상태에서 값을 읽는 함수' if t<125.25 else '미래 상태에서 값을 읽으면')
 grid(425,920)
 ln((98,664),(950,664),M,2,.6);ln((524,429),(524,912),M,2,.6)
 txt(941,705,'x₁',35,M,5);txt(478,449,'x₂',35,M,5)
 for j in [1,2,3]:
  path([(524+236*base(q)[j,0],664-141*base(q)[j,1]) for q in np.linspace(0,1.4,66)],X,4,.6)
 def pos(a,b):return (O+236*a,664-141*b)
 u=p(125.25,129.1) if t>=119.1 else p(114.55,118.85)
 s=.72*u
 path([pos(*base(j)[0]) for j in np.linspace(0,.72,80)],D,4,1,False,True)
 path([pos(*base(j)[0]) for j in np.linspace(0,s,80)],Y,6)
 start=pos(*base(0)[0]);q=pos(*base(s)[0])
 circle(start,13,Y,3)
 point(q,G,13)
 txt(start[0]-51,start[1]+42,'x',53,Y,3)
 txt(q[0]-13,q[1]-94,'Fₜ(x)',46,G,5,u)
 if t<119.1:
  htext(1075,'상태의 변화',40,Y)
  formulas(1179,'x    →    Fₜ(x)',57,light)
  htext(1395,'함수의 변화로 바라보면?',45,G,a=p(116.2,118.8))
 elif t<125.25:
  htext(353,'관측함수  g',42,light)
  for j,(name,val,col) in enumerate([('g₁(x) = x₁','1.55',X),('g₂(x) = x₂','−1.43',Y),('g₃(x) = x₁²','2.4025',G)]):
   a=p(119.15+j*1.18,120.45+j*1.18)
   formulas(1053+j*149,name,55,col,324,a)
   formulas(1053+j*149,'=  '+val,56,light,753,a)
 else:
  formulas(355,'g(x) = x₁²',51,G)
  formulas(1063,'g(Fₜ(x))  =  '+f'{base(s)[0,0]**2:.3f}',58,G)
  panel(O,1295,840,173,Y,p(127,128.9))
  formulas(1294,'(Uₜ g)(x) = g(Fₜ(x))',62,light,a=p(126.8,128.6))
def linearity(t):
 header('05    /    KOOPMAN','두 함수를 먼저 더하면' if t<134.45 else '각각 옮긴 뒤 더해도' if t<139.45 else '함수에 대한 선형성')
 formulas(380,'(Uₜ g)(x)  =  g(Fₜ(x))',52,M)
 steps=[('Uₜ (a g + b h)',light,130.45),('(a g + b h) ∘ Fₜ',G,132.15),('a (g ∘ Fₜ) + b (h ∘ Fₜ)',X,134.6),('a Uₜ g + b Uₜ h',Y,136.58)]
 for j,(expr,col,tm) in enumerate(steps):
  y=586+j*185
  a=p(tm,tm+1.32)
  if j:txt(139,y,'=',56,M,5,a)
  formulas(y,expr,59,col,551,a)
  if j in (0,3):panel(551,y,705,138,col,p(137.95,139.41))
 if t>=139.45:
  htext(1314,'상태의 변화는 비선형이어도',40,G,a=p(139.5,141.23))
  htext(1430,'관측함수의 선형결합은 보존된다',43,Y,a=p(141.25,144.16))
 else:htext(1394,'a, b는 상수',38,M)
def powers(t):
 header('06    /    CLOSURE','몇 개의 좌표면 충분할까?' if t<150.05 else '제곱을 미분하면' if t<158 else '끝없이 늘어나는 좌표')
 if t<150.05:
  for j,(s,col) in enumerate([('x₁',X),('x₂',Y),('x₁²',G)]):
   x=O+(j-1)*241
   circle((x,593),91,col,3,p(145.1,146.1))
   txt(x,593,s,75,col,5)
  htext(876,'세 좌표만으로 닫힌 경우',45,M)
  formulas(1122,'x,   x²,   x³,   …',72,G,a=p(146.9,148.56))
  htext(1370,'다른 운동에서도 가능할까?',44,light,a=p(148,149.46))
  return
 deriv(439,379,'x',light,70)
 formulas(379,'=  x²',69,G,570)
 vals=['x','x²','x³','x⁴','x⁵','x⁶','x⁷','x⁸']
 times=[150.12,155.1,158.66,161.73,162.68,163.42,164.04]
 for j,at in enumerate(times):
  y=551+j*126
  a=p(at,at+min(1.32,.68 if j>2 else 1.32))
  b=p(at+(.83 if j<=2 else .28),at+(2.61 if j<=2 else .86))
  if j:
   v=p(at,at+1.03)
   txt(*mix((726,y-126),(423,y),v),vals[j],56,X,5,a)
  else:txt(423,y,vals[j],56,X,5,a)
  txt(294,y,'d/dt',45,M,3,a)
  txt(536,y,'=',51,M,5,a)
  if j:txt(651,y,str(j+1),54,light,5,b)
  txt(726,y,vals[j+1],56,G,5,b)
  if j<6:
   ln((736,y+41),(441,y+85),D,2,p(times[j+1],times[j+1]+.98),True)
 if t<166.8:
  txt(O,1443,'⋮',67,G,5,p(164,165))
 else:
  box(O,1419,855,130,B,1)
  htext(1420,'거듭제곱만으로는 유한하게 닫히지 않는다',39,G,a=p(166.85,168.51))
def draw(t):
 ink(B);c.paint()
 if t<6.15:field(t)
 elif t<14.6:geom(t,True)
 elif t<36.95:field(t)
 elif t<64.85:lift_algebra(t)
 elif t<83.95:assembly(t)
 elif t<114.55:geom(t)
 elif t<130.45:evolution(t)
 elif t<145.1:linearity(t)
 elif t<171.6:powers(t)
 else:geom(t,final=True)
def frame(t):
 clock.set_value(t)
 for cut in [6.15,14.6,20.35,28.45,36.95,51.5,64.85,83.95,114.55,119.1,125.25,130.45,145.1,150.05,171.6]:
  if cut<=t<cut+.30:
   clock.set_value(cut-.001);draw(cut-.001);clock.set_value(t)
   c.push_group();draw(t);c.pop_group_to_source();c.paint_with_alpha(p(cut,cut+.30))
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
class KoopmanShort:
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
   for index in range(5399):
    frame((index+.5)/30)
    pic=conv.reformat(av.VideoFrame.from_numpy_buffer(buf,format='bgra'),format='yuv420p')
    pic.pts=index
    for packet in st.encode(pic):dst.mux(packet)
    if index%900==0:print(index,flush=True)
   for packet in st.encode():dst.mux(packet)
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(root/'exports/쿠프만.mp3'),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(root/'exports/koopman01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([4,17,26,35,42,49,59,68,74,81,122,129,136,144,158,166])
 else:KoopmanShort().render()










