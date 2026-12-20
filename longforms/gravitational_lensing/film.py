import os,re,sys,bisect,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera, Circle, Polygon, VMobject,ValueTracker,TAU,linear
from pathlib import Path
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

from plan import *
import av
from fractions import Fraction
sys.path.insert(0,str(ROOT/'media/lens_packages'))



folder=D;D='334966'
os.environ['MPLCONFIGDIR']=str(media/'fonts')
import cv2,matplotlib as mpl
from matplotlib.mathtext import MathTextParser
from matplotlib.font_manager import FontProperties
mpl.rcParams['mathtext.fontset']='stix'
parser=MathTextParser('agg')
cv2.setNumThreads(2)
@cache(400)
def mathmask(s,n):
 result=parser.parse('$'+s+'$',dpi=72,prop=FontProperties(size=n))
 arr=np.pad(np.asarray(result.image),((3,3),(3,3)))
 arr=np.pad(arr,((0,0),(0,-arr.shape[1]%4)))
 return cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_A8,arr.shape[1],arr.shape[0])
def eq(x,y,s,n=52,h=W,a=1,width=760):
 if a<=0:return
 g=mathmask(s,n);k=min(1,width/g.get_width())
 c.save();c.translate(round(x),round(y));c.scale(k,k);ink(h,a)
 c.mask_surface(g,-g.get_width()//2,-g.get_height()//2);c.restore()
def segment(j,k,a=0,b=1):
 return ease((i+u-j-a)/(k-j+b-a))
def osc(a,b):return sin(pi*segment(a,b))**2
def box(x,y,w,h,col,a):
 c.rectangle(x-w/2,y-h/2,w,h);ink(col,a);c.fill()
def circle(o,r,h=G,w=4,a=1,start=0,end=tau):
 if r<=0 or a<=0:return
 c.new_path();c.arc(*o,r,start,end);ink(h,a);c.set_line_width(w);c.stroke()
def polar(t):return complex(cos(t),sin(t))
def inv(z):return 1/z.conjugate()
def F(z):return z-inv(z)
def roots(s):return (s+sqrt(s*s+4))/2,(s-sqrt(s*s+4))/2
def num(x):return ('%.2f'%(0 if abs(x)<.005 else x)).replace('-','−')
def data(x,y,s,col=G,n=48,a=1):txt(x,y,s,n,col,1,a)
def group(fn,a):
 if a<=0:return
 if a>=1:return fn()
 c.push_group();fn();c.pop_group_to_source();c.paint_with_alpha(a)
def clip(x,y,w,h):
 c.save();c.rectangle(x-w/2,y-h/2,w,h);c.clip()
def rail(x,y,w,t,h=G):
 ln((x,y),(x+w,y),D,8);ln((x,y),(x+w*t,y),h,7);point((x+w*t,y),h,9)
def caption(s):
 for a,b in [('제트','z'),('더블유','w'),('이분의 일','1/2'),('일 점 오','1.5'),('삼십 도','30도'),('일 더하기 아이 티','1 + it'),('마이너스 ','−'),('알의 네제곱','r⁴'),('알 제곱','r²'),('알의 역수','r의 역수'),('알이라고','r이라고'),('알에서','r에서'),('알인','r인'),('알로','r로'),('알에 대해','r에 대해'),('알의','r의'),('엑스 제곱 빼기 에스 엑스 빼기 일은 영','x² − sx − 1 = 0'),('엑스 제곱 더하기 와이 제곱은 일','x² + y² = 1'),('엑스 제곱','x²'),('와이 제곱','y²'),('엑스','x'),('와이','y'),('에스 제곱','s²'),('에스를','s를'),('에스는','s는'),('에스,','s,'),('에스에','s에'),('티 제곱','t²'),('티를 곱','t를 곱'),('티라고','T라고'),('티를 적용','T를 적용'),('에프','F'),('함수 비','함수 B'),('십육분의 십오','15/16'),('십오분의 십육','16/15'),('십오분의 일','1/15'),('−십오','−15'),('−이를','−2를'),('이에서 1/2','2에서 1/2'),('플러스 일과 −일','+1과 −1'),('일 더하기 t²','(1 + t²)'),('r²분의 일','1/r²')]:
  s=s.replace(a,b)
 s=s.replace('−일입니다','−1입니다').replace('s²에 사를','s²에 4를').replace('s에 영을','s에 0을').replace('일에서 이 음수','1에서 이 음수').replace('반지름이 일인','반지름이 1인').replace('실수축의 눈금 일을','실수축의 눈금 1을').replace('고유값은 이,','고유값은 2,').replace('영이','0이').replace('항상 일이','항상 1이').replace('곱이 일이라는','곱이 1이라는').replace('일에서 r','1에서 r').replace('일에 r','1에 r').replace('영을 대입','0을 대입').replace('영에 가까워','0에 가까워')
 width=lambda a:font(40,0).getlength(a)
 if width(s)<1690:return [s]
 pairs=[(s[:j],s[j+1:]) for j,ch in enumerate(s) if ch==' ']
 return min(pairs,key=lambda p:max(map(width,p))-(90 if p[0].endswith((',','고','면','서')) else 0))
caps=[[]]+[caption(s) for j,a,b,s in rows]
assert max(font(40,0).getlength(l) for pair in caps for l in pair)<1710
class Plane:
 def __init__(self,x=550,y=494,r=158,w=915,h=666,center=0j):
  self.x=x;self.y=y;self.r=r;self.w=w;self.h=h;self.center=center
 def __call__(self,z=0):
  z-=self.center;return self.x+self.r*z.real,self.y-self.r*z.imag
 def crop(self):clip(self.x,self.y,self.w,self.h)
 def axes(self,unit=True,grid=1,labels=True):
  self.crop();x,y=self();r=self.r
  for k in range(-10,11):
   for p,q in [((x+r*k/2,100),(x+r*k/2,900)),((0,y+r*k/2),(1920,y+r*k/2))]:
    ln(p,q,M if not k else D,2 if not k else 1,.63 if not k else grid*(.58 if k%2==0 else .32))
  if unit:circle(self(),r,M,2,.83)
  if labels:
   for j in [-1,1]:
    txt(*self(j-.16j),str(j).replace('-','−'),29,M,1)
  c.restore()
 def curve(self,z,h,w=4,a=1):
  self.crop()
  path(list(zip(self.x+(z.real-self.center.real)*self.r,self.y-(z.imag-self.center.imag)*self.r)),h,w,a)
  c.restore()
 def vec(self,z,h=X,base=0,w=6):
  arrow(self(base),self(z),h,w);point(self(z),h,9)
 def line(self,z,q,h=M,w=3,a=1,dash=False):ln(self(z),self(q),h,w,a,dash=dash)
def heading(x,s,h=M,y=135):txt(x,y,s,34,h)
def panel(s):heading(1450,s,G,201)
def pair(r=153):
 p=Plane(473,478,r,800,591);q=Plane(1447,478,r,800,591)
 p.axes();q.axes(False)
 heading(473,'관측 평면   z',X);heading(1447,'광원 평면   w',G)
 arrow((905,478),(1016,478),M,4);eq(960,420,'F',45,G)
 return p,q
def grid(p,m,b,h=X,a=.74):
 # F = m Id + b R; split lines at the pole.
 for k in range(-6,7):
  for axis in [1,1j]:
   for t in ([np.linspace(-3,-.04,96),np.linspace(.04,3,96)] if not k else [np.linspace(-4,4,179)]):
    z=(k/2+1j*t)*axis
    p.curve(m*z+b*inv(z),h if axis==1 else Z,2,a*(.56 if k%2 else 1))
def putim(arr,x,y,a=1):
 surf=cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_RGB24,arr.shape[1],arr.shape[0])
 c.save();c.set_source_surface(surf,round(x-arr.shape[1]/2),round(y-arr.shape[0]/2));c.paint_with_alpha(a);c.restore()
@cache(2)
def photo(name):
 return cv2.cvtColor(cv2.imread(str(folder/name)),cv2.COLOR_BGR2BGRA)
def real(x,y,scale=1,al=1):
 c.save();c.translate(x,y);c.scale(scale,scale);putim(photo('NGC6505.jpg'),0,0,al);c.restore()
def credit():
 txt(960,867,'ESA/Euclid/Euclid Consortium/NASA    ·    J.-C. Cuillandre, G. Anselmi, T. Li',25,M,2)
def sky():
 if i<5:
  z=segment(1,3);real(ler(960,544,step(1)),477,.86+.033*z)
  credit()
  txt(1455,272,'아인슈타인 고리',55,W,a=step(1))
  data(1455,358,'Euclid    /    NGC 6505',M,37,step(1))
  # Thin-lens ray cross-section.
  if i>=2:
   b=1.1*(1-step(3,0,.63))
   for j,v in enumerate(roots(b)):
    pts=[(1090,613),(1440,613-102*v),(1790,613-204*b)]
    path(pts,[X,Y][j],4,step(2))
    s=(T*.32)%1;point(mix(pts[2],pts[1],2*s) if s<.5 else mix(pts[1],pts[0],2*s-1),G,7)
   point(pts[-1]);point(pts[0],W)
   dot((1440,613),25,D);circle((1440,613),34,M,2)
   if i==4:eq(1440,799,r'w=z-\frac{1}{\bar z}',49,G,step(4))
  return
 p,q=pair(147)
 s=(1.15-.79*osc(7,8))*(1-step(10,0,.65));a=.64*sin(pi*segment(6,9))
 for k,v in enumerate(roots(s)):
  z=v*polar(a);p.vec(z,[X,Y][k]);point(q(F(z)),G)
 if 7<=i<=9:
  x=p(roots(s)[0]*polar(a));y=q(s*polar(a))
  v=segment(7,8)
  for shift in [0,.5]:
   h=(v*2+shift)%1
   dot((ler(x[0],y[0],h),ler(x[1],y[1],h)-86*sin(h*pi)),9,G,sin(pi*h))
  circle(p(),p.r,X,4,osc(8,8))
 if i>=10:
  circle(p(),p.r,X,6,1,0,tau*step(10,.65,1))
 eq(960,817,r'w=F(z)=z-\frac{1}{\bar z}',49,W)
 if i>=9:
  data(473,807,'2' if s else '∞',X,58)
  data(1447,807,'|w| = '+num(s))
def inverse():
 p=Plane(550,493,173);p.axes(False)
 circle(p(),p.r,M,3,1,0,tau*step(13,0,.75))
 a=pi/6+.18*osc(17,17)+.29*osc(21,23)
 r=2-step(18)*.42-step(19)*.58-step(20)*.52
 z=polar(a)*r
 p.line(0,2.43*polar(a),M,2,.8,True)
 if i>=14:
  p.vec(z*step(14,0,.68))
  circle(p(),62,G,4,1,-a,0)
 if i>=15:
  k=step(15);q=complex(z.real,z.imag*(1-2*k))
  if i==15:p.line(z,q,M,3,.9,True)
  s=step(16);q=polar(ler(-a,a,s))*ler(r,1/r,s) if i>=16 else q
  p.vec(q,Y)
  if i>=22:
   p.vec(polar(a)*ler(1/r,r,step(22)),G,w=3)
 panel('원에 대한 반전' if i>=23 else '켤레복소수와 역수')
 eq(1450,353,r'R(z)=\frac{1}{\bar z}',67,Y)
 if i<17:
  eq(1450,529,r'z=2e^{i\pi/6}',54,X,step(14))
  eq(1450,652,r'\bar z=2e^{-i\pi/6}',52,M,step(15))
  eq(1450,776,r'R(z)=\frac{1}{2} e^{i\pi/6}',50,Y,step(16))
 else:
  data(1450,522,num(r)+'   ×   '+num(1/r)+'   ≈   1',W,49)
  rail(1180,616,540,r/2.25,X);rail(1180,686,540,1/r/2.25,Y)
  eq(1450,793,r'R(R(z))=z',54,G,step(22))
def line():
 p=Plane(540,488,308,895,676,.56+0j);p.axes()
 v=segment(25,26,.7,.9)
 t=np.linspace(-22,22,1900);z=1+1j*t
 p.line(1-1.08j,1+1.08j,X,4,step(25))
 if i>=25:
  p.curve(z/np.abs(z)**(2*v),Y,5,step(25))
  for b in np.arange(-4,4.1,.25):
   q=1+1j*b;p.crop();dot(p(q/abs(q)**(2*v)),5,Y,step(25));c.restore()
 t=.91*cos(segment(27,33)*pi*3)
 z=1+1j*t;q=inv(z)
 if i>=27:
  p.line(0,z,G,3,.7,True);p.vec(z);p.vec(q,Y)
  p.line(q,q.real,M,2,.8,True);p.line(q,q.imag*1j,M,2,.8,True)
 if i>=33:
  p.line(.5,.5+.5j,G,4);point(p(.5),G,8)
  dot(p(),11,B);circle(p(),11,Y,3)
 panel('직선이 그리는 원')
 eq(1450,333,r'z=1+it',60,X,step(25))
 eq(1450,468,r'R(z)=\frac{1}{1-it}=\frac{1+it}{1+t^2}',47,Y,step(28))
 if i<=31:
  eq(1450,623,r'u=\frac{1}{1+t^2},\quad v=\frac{t}{1+t^2}',48,W,step(29))
  eq(1450,774,r'u^2+v^2=\frac{1+t^2}{(1+t^2)^2}'+('=u' if i>=31 and u>.45 else ''),48,G,step(30))
 else:
  eq(1450,623,r'u^2-u+v^2=0',52,W)
  eq(1450,763,r'(u-\frac{1}{2})^2+v^2=\frac{1}{4}',55,G,step(32))
  txt(541,839,'원점은 제외',32,Y,a=step(34))


def gridview():
 if i<=39:
  v=step(37);b=segment(37,38,.42,.73)
  for j,x in enumerate([ler(960,478,v),1442]):
   if j and not v:continue
   p=Plane(x,488,154,788,615);p.axes(True,0,False)
   grid(p,1-j*b,j*b,[X,Y][j],(v if j else step(36))*.78)
   if i>=38:
    t=np.linspace(-20,20,740);curve=1+1j*t
    p.curve(curve if not j else (1-b)*curve+b*inv(curve),G,4,step(38,.2,.6))
    z=1+1.8j*cos(segment(38,39)*tau)
    point(p(z if not j else (1-b)*z+b*inv(z)),G)
   eq(x,825,[r'\mathrm{Id}(z)=z',r'R(z)=1/\bar z'][j],48,[X,Y][j],1 if not j else v)
  return
 if i<=47:
  p=Plane(489,483,200,801,622,.38);q=Plane(1440,483,200,795,622,.38)
  p.axes();q.axes(False)
  heading(489,'항등 변환과 반전');heading(1440,'두 위치의 차',G)
  v=segment(44,46);t=ler(1.27,-1.27,v)
  z=1+1j*t;b=inv(z);w=F(z)
  p.line(1-1.53j,1+1.53j,X,4);circle(p(.5),100,Y,4)
  p.vec(z);p.vec(b,Y)
  if i>=41:
   base=b*(1-step(42))
   arrow(p(base),p(base+w*step(41)),G,6)
  if i>=43:q.vec((z-(1-step(47,0,.15)+step(47,.20,.91))*b) if i==47 else w*step(43),G)
  if i>=44:
   zpath=1+1j*np.linspace(1.27,t,141)
   q.curve(zpath-((1-step(47,0,.15)+step(47,.20,.91)) if i==47 else 1)*inv(zpath),G,5)
  if i==47:
   k=1-step(47,0,.15)+step(47,.20,.91)
   grid(p,1,0,a=.48*step(47,0,.22))
   grid(q,1,-k,a=.77*step(47,.13,.23))
   for d in np.arange(-1.4,1.5,.2):
    z0=1+1j*d
    dot(q(z0-k*inv(z0)),5,G,step(47,0,.21))
   dot(p(),9,B);circle(p(),10,Y,3)
   data(960,693,'λ = '+num(k),G,33)
  eq(489,837,r'z \qquad R(z)',45,M)
  eq(1440,837,r'z-\lambda R(z)' if i==47 else r'z-R(z)',49,G,step(41))
  return
 p=Plane(553,494,162);p.axes()
 r=1.95-1.46*segment(50,52,.6,.56)
 a=.45+.19*osc(48,51);z=r*polar(a)
 grid(p,1,-1,a=.36*step(53))
 p.vec(z);p.vec(inv(z),Y,w=4)
 if i>=50:
  offset=0j
  p.vec(offset+F(z),G,offset)
 panel('반지름과 부호')
 eq(1450,337,r'z=re^{i\theta}',53,X)
 eq(1450,468,r'R(z)=\frac{1}{r} e^{i\theta}',53,Y)
 eq(1450,625,r'F(z)=\left(r-\frac{1}{r}\right)e^{i\theta}',53,G,step(50))
 data(1450,767,num(r)+' − '+num(1/r)+' ≈ '+num(r-1/r),W,49,step(50))
def symmetry():
 p,q=pair(157)
 t=segment(64,72);a=.54*segment(64,65)+tau*segment(69,72)
 z=(2-.37*sin(t*pi)**2)*polar(a);b=-inv(z);w=F(z)
 p.vec(z)
 p.line(-2.08*polar(a),2.08*polar(a),M,2,.5,True)
 if i>=57:q.vec(w*step(57),G)
 if i>=58:
  progress=step(58,0,.48);ang=pi*step(58,.49,.98)
  h=polar(a+ang)*ler(abs(z),1/abs(z),progress)
  p.vec(h,Y)
  if i==58:circle(p(),p.r/2,Y,3,.8,-ang,0)
 if i==66:
  w2=b*ler(1,abs(z)**2,step(66))
  p.line(b,w2,G,5);circle(p(w2),17,G,4)
 if 67<=i<=68:
  base=-z*(1-step(68))
  arrow(p(base),p(base+w*step(67)),G,4)
 if i>=60:
  v=step(60);pnt=ler(b,F(b),v)
  circle(q(pnt),21,Y,4)
 if 69<=i<=72:
  angles=np.linspace(.54,a,150)
  ts=np.linspace(5/9,t,150)
  curve=(2-.37*np.sin(ts*pi)**2)*np.exp(1j*angles)
  for pl,zs,h in [(p,curve,X),(p,-inv(curve),Y),(q,F(curve),G)]:
   pl.curve(zs,h,3,.72)
 if i<=63:
  if i>=62:
   for j,h in enumerate([X,Y]):
    xx=[485,1410][j];v=step(62)
    dot((xx-56*cos(pi*v),730-28*sin(pi*v)),8,h)
    dot((xx+56*cos(pi*v),730+28*sin(pi*v)),8,G)
  eq(485,821,r'2-\frac{1}{2}=1.5',48,X,step(57))
  eq(1410,821,r'-\frac{1}{2}-(-2)=1.5',48,Y,step(60))
  if i>=62:
   for x in [485,1410]:ln((x-132,874),(x-132+264*step(62),874),G,3)
 else:
  eq(468,821,r'T(z)=-R(z)',48,Y,step(65))
  eq(1403,821,r'R(T(z))=-z' if i<67 else r'F(T(z))=-R(z)+z'+('=F(z)' if i>=68 else ''),48,G,step(66))
def rootsview():
 p=Plane(545,496,170,925,676);p.axes()
 a=.62*(1-segment(75,77));v=polar(a)
 s=1.5-.92*osc(78,82)-1.5*step(84)
 if i>=86:a=pi/2*segment(86,88)-pi/2*step(89,0,.22)+pi*segment(89,90,.23,.86);v=polar(a)
 p.crop();p.line(-3*v,3*v,W,3,.68);c.restore()
 for j,x in enumerate(roots(s)):
  p.vec(v*x,[X,Y][j])
 if i<=85:point(p(v*s),G,10)
 if i>=89:
  for j,h in enumerate([X,Y]):
   ang=pi*segment(89,90,.23,.86)
   circle(p(),p.r,h,6,1,j*pi-ang,j*pi)
 panel('해를 찾을 직선' if i<=83 else '어느 직선을 선택할까?')
 if i<84:
  eq(1450,328,r's=x-\frac{1}{x}',51,W,step(76))
  eq(1450,467,r'x^2-sx-1=0',52,W,step(79))
  eq(1450,597,r'\Delta=s^2+4>0',50,G,step(80))
  if i>=77:
   data(1450,721,'s = '+num(s),G,42)
   for j,x in enumerate(roots(s)):
    data(*p(x+.31j),num(x),[X,Y][j],36)
  eq(1450,812,r'x_+ x_-=-1',51,X,step(82))
  if i<77:
   eq(1450,504,r'F(z)=\left(1-\frac{1}{|z|^2}\right)z',52,G)
   txt(1450,687,'원점과 같은 직선 위',39,M)
 else:
  eq(1450,367,r's=0\ \Rightarrow\ x^2=1',53,W,step(84))
  eq(1450,520,r'x=\pm 1',75,X,step(85))
  data(1450,699,f'{degrees(a):.1f}°',G,52,step(86))
def preimage():
 p=Plane(545,490,248);p.axes()
 a=tau*segment(91,95);z=polar(a)
 circle(p(),248,X,5);point(p(z));point(p(-z),Y)
 if i<=95:
  panel('복소평면에서 해 구하기')
  for j,s in enumerate([r'z-\frac{1}{\bar z}=0',r'z\bar z=1',r'(x+iy)(x-iy)=1',r'x^2+y^2=1']):
   eq(1450,339+j*145,s,55,[W,W,M,G][j],step(92+j))
 else:
  q=Plane(1445,490,248,786,629);q.axes(False)
  heading(545,'관측 평면',X);heading(1445,'광원 평면',G)
  v=step(98)
  for k in range(48):
   e=polar(k*tau/48)
   dot(p(e),6,Y,step(97))
   dot(q(e*(1-v)),6,G,step(97))
  point(q(),G)
  for k in range(5):
   b=polar(tau*(segment(96,102)+k/5))
   point(p(b),X,10)
  eq(970,837,r'F^{-1}(0)=\{z:|z|=1\}',52,G,step(99))
  if i>=101:
   for j in range(5):circle(p(),248,G,22-j*4,.15*step(101))
   circle(p(),248,G,6,step(101))
   txt(978,435,'아인슈타인 고리',34,G,a=step(102))



def jac(r):return 1+r**-2,1-r**-2
def zoom():
 # The nonlinear difference quotient uses the exact F, before taking its limit.
 z=1.43+.0j;h=.53*2**(-5*segment(107,108))
 p=Plane(460,505,197,786,578,1.38);q=Plane(1425,505,304,795,578,F(z))
 a=step(105);b=step(106)
 heading(460,'관측 평면의 작은 격자',X);heading(1425,'변환된 격자',G)
 p.axes();q.axes(False)
 def mapped(t):return F(z)+(F(z+h*t)-F(z))*.53/h
 for j in np.linspace(-1,1,11):
  for v in [j+1j*np.linspace(-1,1,90),np.linspace(-1,1,90)+1j*j]:
   p.curve(z+v*h,X,2,.61);q.curve(mapped(v),G,2,.8)
 for j,v in enumerate([1,1j]):
  col=[X,Y][j]
  p.vec(z+v*h*a,col,z)
  q.vec(F(z)+b*(mapped(v)-F(z)),col,F(z))
 point(p(z),W);point(q(F(z)),W)
 arrow((869,491),(1010,491),G,4)
 eq(941,431,'F',45,G)
 data(453,838,'h = '+f'{h:.3f}',X,41)
 if i<109:data(1431,836,'× '+num(.53/h),G,48)
 else:eq(1431,837,r'\frac{F(z+h\,v)-F(z)}{h}\ \longrightarrow\ J_F(z)\,v',42,G)
def rates():
 p=Plane(517,490,169);p.axes()
 radial=i>=115
 panel('반지름 방향의 변화율' if radial else '접선 방향의 변화율')
 b=.57*segment(111,111)+.19*osc(112,114)
 r=1.58+.69*segment(116,116)
 d=polar(b);z=r*d
 for j,(w,col) in enumerate([(z,X),(inv(z),Y)]):
  if not radial:
   circle(p(),p.r*abs(w),col,2,.3)
   circle(p(),p.r*abs(w),col,9,1,-b,0)
   p.line(0,abs(w),M,2,.7,True)
  else:
   start=(1.58 if not j else 1/1.58)*d
   p.line(start-.065j*d,start+.065j*d,col,4)
   if i>=116:
    shift=d*.19j
    arrow(p(start+shift),p(w+shift),col,5)
  p.vec(w,col,w=5)
 if not radial:
  eq(1450,329,r'r\,\Delta\theta',56,X,step(111))
  eq(1450,456,r'\frac{1}{r}\,\Delta\theta',54,Y,step(111,.28,.95))
  eq(1450,614,r'\frac{(1/r)\,\Delta\theta}{r\,\Delta\theta}=\frac{1}{r^2}',52,W,step(112))
  eq(1450,789,r'\lambda_t=1-\frac{1}{r^2}',53,G,step(114))
  data(517,842,'Δθ = %.1f°'%degrees(b),W,38)
 else:
  data(1450,351,'r  =  '+num(r),X,52)
  data(1450,488,'1/r  =  '+num(1/r),Y,52)
  eq(1450,630,r'\frac{d}{dr}\frac{1}{r}=-\frac{1}{r^2}',50,W,step(117))
  eq(1450,785,r'\lambda_r=1+\frac{1}{r^2}',54,G,step(118))
def mat(x,y,vals,alpha=(1,1,1,1),n=50):
 for j in [-1,1]:
  edge=x+j*268
  path([(edge-19*j,y-133),(edge,y-133),(edge,y+133),(edge-19*j,y+133)],W,4)
 for k,s in enumerate(vals):
  a=x+(k%2-.5)*246;b=y+(k//2-.5)*127;h=[X,M,M,Y][k]
  box(a,b,230,115,h,.075*alpha[k]);eq(a,b,s,n,h,alpha[k],214)
def basisplot(p,r,vecscale=.6):
 p.axes();p.vec(r+vecscale,X,r);p.vec(r+1j*vecscale,Y,r)
 circle(p(),p.r,G,3,.8);point(p(r),G)
def matrix():
 r=1.68-.68*segment(124,126,0,.36)
 a,b=jac(r)
 p=Plane(491,507,184,808,600,.85);basisplot(p,r)
 heading(489,'반지름 · 접선 기저',M)
 heading(1420,'야코비 행렬',G)
 eq(1420,252,r'J_F',55,W)
 if i<=123:
  if i<=120:
   a0=segment(119,120)
   for j,w0 in enumerate([.6,.6j]):
    circle(p(r+w0),19,[X,Y][j],4,sin(pi*a0))
   for j in [-1,1]:
    x0=1420+268*j
    for direction in [-1,1]:
     ln((x0,459),(x0,459+direction*133*a0),G,4,.72)
  mat(1420,459,[r'1+\frac{1}{r^2}','0','0',r'1-\frac{1}{r^2}'],[step(121,0,.42),step(122),step(122),step(121,.43,.92)])
  eq(1420,723,r'J_F e_r=\lambda_r e_r',44,X,step(122))
  eq(1420,811,r'J_F e_t=\lambda_t e_t',44,Y,step(123))
  eq(483,829,r'e_r=(1,0),\quad e_t=(0,1)',45,M,step(120))
  for j in range(2):
   v=step(121,.04+.43*j,.45+.43*j)
   if 0<v<1:
    pt=mix(p(r+[.6,.6j][j]),(1297+246*j,396+127*j),v)
    point(pt,[X,Y][j])
 else:
  mat(1420,459,[num(a),'0','0',num(b)])
  data(477,825,'r = '+num(r),G)
  base=(1173,776)
  arrow(base,(1173+201*a,776),X,9)
  arrow(base,(1173,776-235*b),Y,9)
  point(base,W)
  data(1481,823,'λᵣ = '+num(a),X,38)
  data(1066,677,num(b),Y,38)
def kernel():
 heading(458,'서로 다른 두 입력',M);heading(1460,'두 결과가 겹치는 곳',G)
 p=Plane(453,486,187,710,567,.65);q=Plane(1451,486,187,710,567,1)
 for pl in [p,q]:pl.axes(False)
 for j,k in enumerate([1,-1]):
  h=[X,Y][j];v=step(127,.4*j,.52+.4*j)
  w=(.6+.55*osc(128,132))*k
  z=(1+1j*w)*v
  p.vec(z,h);p.line(z,z.real,h,3,.7,True)
  tip=2+1j*w*(1-step(129,0,.65))
  if i>=129:
   arrow(q(),q(tip),h,10-5*j);circle(q(tip),16+9*j,h,5)
  data(445,794+j*63,f'(1,  {num(w)})',h,39,v)
 mat(960,469,['2','0','0','0'],n=45)
 if i>=130:box(1083,469,221,246,Y,.13*step(130))
 eq(960,226,r'J_F\quad (r=1)',46)
 if i>=129:eq(1457,834,'(2,0)',52,G)
 if i>=131:
  arrow((1135,708),(786,708),M,4)
  ln((937,688),(979,730),Y,6);ln((937,730),(979,688),Y,6)
  txt(960,807,'역행렬 없음' if i<133 else '특이점',37,Y)
def quad(o,x,y,numbers=False):
 a,b=o;points=[o,(a+x,b),(a+x,b-y),(a,b-y),o]
 path(points,G if y>=0 else Y,a=.15,fill=True)
 path(points,G if y>=0 else Y,3)
 arrow(o,points[1],X,7);arrow(o,points[3],Y,7)
 if numbers:
  for j,k in enumerate((0,1,3)):
   px,py=points[k];dot((px,py),19,B);circle((px,py),19,W,2)
   data(px,py,str(j+1),W,25)
 return points
def flip():
 r=1-.42*segment(134,136)+.99*step(137)-1.02*step(138)+.89*step(141)
 a,b=jac(r)
 p=Plane(440,495,184,715,600,.48)
 p.axes();circle(p(),p.r,G,4)
 p.line(0,r,G,5);point(p(r))
 heading(437,'선택한 위치',M);data(435,836,'r = '+num(r),G,44)
 heading(1377,'두 방향의 배율',M)
 data(1195,234,'λ₁ = '+num(a),X,42);data(1560,234,'λ₂ = '+num(b),Y,42)
 scale=111
 o=(1109,453)
 ln((1030,453),(1719,453),D,3);ln((1109,277),(1109,782),D,3)
 pts=quad(o,scale*a,scale*b,137<=i<=139 and abs(b)>.32)
 if 137<=i<=139:
  tr=3*((T-times[137])*.42%1)
  seq=[pts[0],pts[1],pts[3],pts[0]]
  point(mix(seq[int(tr)],seq[int(tr)+1],tr%1),G,7)
 if i>=140:eq(1375,837,r'\det J_F=(1+r^{-2})(1-r^{-2})=1-r^{-4}',43,G,step(140),909)
def critical():
 p,q=pair(214)
 n=step(142)
 if i>=143:
  point(p(polar(tau*segment(143,145))),G)
 for k in range(80):
  z=polar(k*tau/80)
  if k<80*n:dot(p(z),6,X)
  if i>=144:dot(q(z*(1-step(144))),6,G)
 circle(p(),214,X,4,1,0,tau*n)
 if i>=145:point(q())
 eq(470,822,r'\det J_F=0',49,X)
 txt(470,735,'임계곡선',36,X,a=step(143))
 txt(1447,735,'카우스틱',36,G,a=step(145))
 eq(1447,823,r'F(z)=0',49,G,step(144))
def area():
 heading(490,'바깥쪽 상',X);heading(1430,'안쪽 상',Y)
 for j,x in enumerate([490,1430]):
  r=[2,-.5][j];h=[X,Y][j]
  if i<150:
   p=Plane(x,474,152,787,554);p.axes();point(p(r),h)
   circle(p(),152,M,3)
   data(x,820,'x = '+num(r),h,44)
   if i>=148:
    box(x,681,358,86,B,.96)
    eq(x,681,[r'\det J>0',r'\det J<0'][j],47,h,step(148))
   if i>=149:
    a,b=jac(r);s=90*step(149,0,.6)
    quad(p(r),s/a,s/b,False)
   if i<=148:
    circle(p(r),18+19*osc(146,148),h,4)
    p.line(0,r*segment(146,147),h,5)
  else:
   a,b=jac(r);v=1-step(151)+step(152)
   w=ler(160,160/a,v);ht=ler(160,160/b,v)
   # Equal source squares, inverse linear maps at the two images.
   quad((x-w/2,428+ht/2),w,ht)
   for k in range(1,4):
    xx=x-w/2+k*w/4;yy=428-ht/2+k*ht/4
    ln((xx,428-ht/2),(xx,428+ht/2),M,2,.65)
    ln((x-w/2,yy),(x+w/2,yy),M,2,.65)
   if i==156:
    # The area-equivalent comparison is drawn separately from the distorted patches.
    for k in range(16 if not j else 1):
     box(x-143+19*k,870,15,15,h,step(156,0,.85) if j else clamp(step(156)*16-k))
   if i>=154:eq(x,634,[r'\det J=\frac{15}{16}',r'\det J=-15'][j],45,h,step(154))
   if i>=155:eq(x,782,[r'|\mu|=\frac{16}{15}',r'|\mu|=\frac{1}{15}'][j],50,W,step(155))
 if 150<=i<=153:
  eq(960,748,r'|\mu|=\frac{1}{|\det J|}' if i>=153 else (r'dA_w=|\det J|\,dA_z' if i<152 else r'dA_z=\frac{dA_w}{|\det J|}'),56,G)
 if i>=156:eq(960,481,r'16:1',76,G,step(156))



def finite():
 p,q=pair(186)
 radius=.035+.61*segment(158,159)
 outer,inner=roots(radius);inner=-inner
 circle(p(),p.r*(outer+inner)/2,G,p.r*(outer-inner),.68)
 for b in [inner,outer]:circle(p(),p.r*b,G,2)
 dot(q(),radius*q.r,G)
 if i==157:eq(960,827,r'r\rightarrow 1\quad\Longrightarrow\quad|\mu|\rightarrow\infty',49,G)
 else:
  data(462,827,'A / A₀ = '+num(sqrt(radius**2+4)/radius),G,43)
  data(1445,827,'R = '+num(radius),G,43)
@cache(8)
def mapxy(n,r,mode):
 v=(np.arange(n,dtype=np.float32)-n/2)/r
 x,y=np.meshgrid(v,v)
 if mode:
  scale=1-1/np.maximum(x*x+y*y,.001)
  x=x*scale;y=y*scale
  x[n//2,n//2]=100.0
 return x,y
@cache(1)
def hubble():
 # Center the Hubble field on the nucleus, then taper the boundary of the crop.
 raw=photo('M74.jpg')
 h,w=raw.shape[:2];cx,cy=round(.442*w),round(.646*h)
 s=min(cx,cy,h-cy,w-cx)-12
 data=cv2.resize(raw[cy-s:cy+s,cx-s:cx+s],(1400,1400),interpolation=cv2.INTER_AREA)
 x,y=mapxy(1400,700,False)
 alpha=np.clip((1-np.hypot(x,y))*4.3,0,1)[...,None]
 return np.ascontiguousarray((data*alpha+[34,19,9,255]*(1-alpha)).astype('uint8'))
def imageplane(x,y,n,r,s,rad,lens,gal=False,color=1,scan=1):
 xx,yy=mapxy(n,r,lens)
 if gal:
  unit=700/rad
  img=cv2.remap(hubble(),(xx-s)*unit+700,yy*unit+700,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(34,19,9,255))
 else:
  # Evaluate a two-tone disk on source coordinates; origin is excluded.
  img=np.empty((n,n,4),'uint8');img[:]=[34,19,9,255]
  mask=(xx-s)**2+yy**2<rad**2
  img[mask]=[242,198,110,255]
  if color:img[mask&(yy<0)]=[101,202,255,255]
 clip(x,y,n,n)
 if scan<1:
  c.rectangle(x-n/2,y-n/2,n,n*scan);c.clip()
 putim(img,x,y)
 c.restore()
 if scan<1:ln((x-n/2,y-n/2+n*scan),(x+n/2,y-n/2+n*scan),G,3)
def window(x,y,n):
 for j in [-1,1]:
  for k in [-1,1]:
   xx=x+n*j/2;yy=y+n*k/2
   path([(xx-24*j,yy),(xx,yy),(xx,yy-24*k)],M,2)
def gallery(s,radius,gal=False,color=True,scan=1):
 n=636;r=133 if not gal else 207-55*min(1,s/1.27)
 for j,x in enumerate((483,1437)):
  heading(x,['관측 평면   I','광원 평면   B'][j],[G,X][j])
  offset=round(61*min(1,s/1.2)) if gal else 0
  clip(x,488,793 if gal else n,n)
  imageplane(x-offset,488,824 if gal else n,r,s,radius,not j,gal,color,scan if j==0 else 1)
  c.restore()
  if j==0 and not gal:circle((x,488),r,M,2,.64)
  if not gal:window(x,488,n)
 arrow((896,489),(1021,489),M,4)
 eq(955,428,'F',47,G)
def compose():
 gallery(1.5,.32,False,True,step(165))
 t=segment(160,164)
 z=2+.088j+.07*polar(t*tau)
 w=F(z)
 p=Plane(483,488,133);q=Plane(1437,488,133)
 for pl in [p,q]:pl.axes(False,.52,False)
 # A chosen pixel maps onto a luminosity sample and receives its value.
 x=p(z);y=q(w);m=step(162)
 if i<=164:
  ln(x,mix(x,y,m),M,3,.82,dash=True)
  point(x,G);point(mix(x,y,m),X)
  if i>=163:
   dot(mix(y,x,step(163)),15,G if w.imag>0 else '6ec6f2')
 eq(960,834,r'I(z)=B(F(z))' if i<164 else r'I(z)=B\left(z-\frac{1}{\bar z}\right)',47,W)
def disk():
 s=1.5-1.03*segment(170,171)-.47*segment(172,173)
 rad=.31-.286*step(174)+.286*step(175)
 gallery(s,rad,False,i>=168)
 if i<=169:
  for j,v in enumerate(roots(s)):
   x=483+133*v; y=488
   circle((x,y),54,[X,Y][j],3,step(167))
   if i>=168:
    sign=1 if j==0 else -1
    arrow((x,y-142*sign),(x,y-53*sign),G,4)
    txt(x,y-179*sign,'위' if j==0 else '아래',34,G)
  data(484,836,'x = 2.00 ,   −0.50',M,42)
  if i>=168:
   # Two magnified windows sample the same inverse map at the two image centers.
   for k,v in enumerate(roots(1.5)):
    x=1024;y=281+k*398
    dx,dy=mapxy(206,236 if k==0 else 809,False)
    z=v+dx-1j*dy
    w=F(z)-1.5
    arr=np.zeros((206,206,4),'uint8');arr[:]=[34,19,9,255]
    inside=np.abs(w)<rad
    arr[inside]=[242,198,110,255];arr[inside&(w.imag>0)]=[101,202,255,255]
    putim(arr,x,y);circle((x,y),105,[X,Y][k],3)
    ln((483+133*v,488+(-55 if k==0 else 55)),(x-101,y),[X,Y][k],2,.7,dash=True)
 else:
  txt(484,844,'아인슈타인 반지름  =  1',35,G)
  if i>=176:
   ratio=sqrt(rad**2+4)/rad
   t=segment(176,177,0,.43)
   phi=.6+1.92*t
   for x,z0 in [(483,roots(.176)[0]*polar(phi)),(483,roots(.176)[1]*polar(phi)),(1437,.176*polar(phi))]:
    pos=(x+133*z0.real,488-133*z0.imag)
    circle(pos,11,B,5,1-step(177,.18,.48));circle(pos,10,W,2,1-step(177,.18,.48))
   txt(961,623,'면적 확대율',32,M,a=step(177,0,.4))
   data(961,687,'× '+num(ratio),G,44,step(177,0,.48))
   for j,val in enumerate([1,ratio]):
    length=34*val*step(177,.22,.86)
    box(847+length/2,756+j*26,length,13,[X,G][j],1)
 data(1444,836,'s = '+num(s),X,44)
def galaxy():
 s=1.27*(segment(179,180,.86,.31)-step(180,.42,.93))
 gallery(s,.85,True)
 txt(960,829,'M74    ·    ESA/Hubble & NASA, R. Chandar    /    cropped',27,M,2)
 if i>=181:
  def observation():
   box(1424,464,1110,710,B,1)
   heading(1437,'유클리드 관측   ·   NGC 6505',M)
   clip(1437,490,615,615)
   real(1437,490,1.04+.16*step(181,.14,.94));c.restore()
   box(483,135,688,60,B,1)
   heading(483,'점질량 모형   ·   M74를 광원으로 사용',G)
   credit()
  group(observation,step(181,.03,.23))
def end():
 p=Plane(551,487,263,796,663)
 p.axes();a=tau*segment(182,188)
 if i<=183:
  r=1.4-.4*segment(182,183,0,.46);z=r*polar(a)
  p.vec(z);p.vec(inv(z),Y,w=4)
 circle(p(),p.r,X,5)
 if i>=184:
  for k in range(60):
   q=polar(k*pi/30)
   dot(p(q*(1-step(184))),6,G)
  point(p(),G)
 if i>=185:
  z=polar(a)
  arrow(p(z),p(z*1.28),X,6);arrow(p(z),p(z*(1+.36j*(1-step(185)))),Y,6)
  point(p(z),X)
 if i>=186:
  v=step(187)
  for r in range(6):circle(p(),p.r,G,38-r*6,.07*v)
  circle(p(),p.r,G,8,v)
 for j,(label1,formula,col) in enumerate([('반전의 고정점','R(z)=z',X),('원점의 역상','F(z)=0',G),('특이점',r'\det J_F(z)=0',Y)]):
  k=[183,184,185][j];v=step(k)
  y=227+171*j
  txt(1160,y,label1,37,col,a=v)
  eq(1580,y,formula,52,W,v,410)
  if i==188+j:ln((1030,y+71),(1030+716*f(0,.7),y+71),col,4)
 eq(1430,772,r'|z|=1',76,G,step(191))
 if i==192:
  # Euclid ring radius is about one quarter of the image width.
  def close():
   clip(551,488,735,722);real(551,488,1.28);c.restore()
   circle((551,488),263,G,4,1-f(.48,.8))
   credit()
  group(close,f(0,.55))

