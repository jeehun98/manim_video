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
work=root/'media/complexflow02'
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
def mapping(y,unit=False,alpha=1):
 eq(y,'w  =  z  +',69,light,465,alpha)
 eq(y-34,'1' if unit else 'a²',56,G,682,alpha)
 ln((638,y+2),(726,y+2),G,3,alpha)
 eq(y+33,'z',55,G,682,alpha)
def coord(o,s,z):return (o[0]+s*z.real,o[1]-s*z.imag)
def field(o,s,top,bottom,axis=True):
 c.save();c.rectangle(52,top,944,bottom-top);c.clip()
 for x in np.arange(o[0]-12*s,o[0]+12*s,s/2):
  ln((x,top),(x,bottom),D,1.5,.41)
 for y in np.arange(o[1]-12*s,o[1]+12*s,s/2):
  ln((52,y),(996,y),D,1.5,.41)
 if axis:
  ln((52,o[1]),(996,o[1]),M,2,.53);ln((o[0],top),(o[0],bottom),M,2,.53)
def component(o,s,z,clr,u):
 q=coord(o,s,z);foot=(q[0],o[1])
 ln(o,foot,clr,6,u);ln(foot,q,clr,5,u,dash=True)
def vectors(t):
 title=('원 위의 점을 옮기는 법' if t<36.8 else '주코프스키 변환' if t<42.45 else
        '역수를 취하면 각도는?' if t<49.55 else '두 벡터를 더하면')
 header('01    /    COMPLEX MAP',title)
 mapping(388,False,p(30.7,32))
 o=(498,930);s=212
 field(o,s,505,1355)
 theta=pi/3+(.34*(1-p(33,36)))+tau*(1-p(29,33))
 z=1.6*np.exp(1j*theta)
 draw=p(28.3,31.3)
 circle(o,s*1.6,X,5,.85,-theta,-theta+tau*draw)
 q=coord(o,s,z)
 arrow(o,q,X,7);point(q,X,10)
 txt(q[0]+38,q[1]-29,'z',55,X,3)
 txt(931,892,'Re',33,M,3);txt(449,545,'Im',33,M,3)
 if t>32:
  # Reflection and radial inversion, then a parallel translation for addition.
  u=p(42.45,47.1)
  v=ler(1.6,1/1.6,u)*np.exp(1j*theta*(1-2*u))
  a=p(49.55,52)
  start=coord(o,s,a*z);end=coord(o,s,a*z+v)
  if t<42.45:
   v=(1/z)*p(32.2,35)
   end=coord(o,s,v)
  if t>=42.45:
   circle(o,97,X,4,1,-theta,0)
   txt(622,868,'θ',45,X,3,p(45,46.8))
   if u>.5:
    circle(o,97,G,4,1,0,theta*(2*u-1))
    txt(620,1006,'−θ',41,G,3,p(45,46.8))
   if t<49.55:
    component(o,s,z,X,p(45,47.5));component(o,s,v,G,p(47,49.3))
  if a>0:
   ln(o,coord(o,s,v),G,4,.45,dash=True)
  if t>=49.55:
   component(o,s,z,X,p(49.55,51.5))
   foot=coord(o,s,z.real+v.real)
   mid=coord(o,s,z+v.real)
   ln((q[0],o[1]),foot,G,7,p(51,52))
   ln(q,mid,G,4,p(51,52),dash=True)
   ln(mid,end,G,7,p(53,54.7))
   ln(end,foot,Y,6,p(54.7,56.6),dash=True)
  arrow(start,end,G,7)
  dot(end,9,G)
  if 33<t<42.45 or t>=46:
   txt(end[0]+(54 if a<.5 else 64),end[1]+(29 if a<.5 else -47),'1/z',43,G,3)
  if t>54:
   w=coord(o,s,(z+v)*p(54,57.1))
   arrow(o,w,Y,8);point(w,Y,10)
   txt(w[0]+36,w[1]+22,'w',48,Y,3,p(56,57))
  elif 35<t<42.45:
   w=coord(o,s,z+v)
   ln(q,w,G,5,1,dash=True);arrow(o,w,Y,6);point(w,Y,11);txt(w[0]+35,w[1],'w',48,Y,3)
 dot(o,6,W);c.restore()
 if t<42.45:htext(1430,'a = 1      ·      R = 1.6',43,M,k=1)
 elif t<49.55:eq(1420,'R ∠ θ      →      (1/R) ∠ (−θ)',48,light);eq(1492,'θ = 60°',40,M)
 else:
  htext(1400,'가로 성분',34,X,285);eq(1460,'0.800 + 0.3125 = 1.1125',37,X,285)
  htext(1400,'세로 성분',34,G,762,a=p(53,54));eq(1460,'1.386 − 0.541 ≈ 0.845',38,G,762,a=p(53,54))
def outline(center,R,m):
 theta=np.linspace(0,tau,481)+np.angle(1-center)
 z=center+R*np.exp(1j*theta)
 return z+m/z
def trace(o,s,z,h,w=4,a=1,fill=False):
 if a<=0:return
 x=o[0]+s*z.real;y=o[1]-s*z.imag
 c.new_path();c.move_to(x[0],y[0])
 for xx,yy in zip(x[1:],y[1:]):c.line_to(xx,yy)
 ink(h,a)
 if fill:c.close_path();c.fill()
 else:c.set_line_width(w);c.stroke()
def diagram(t):
 title=next(name for end,name in [(66.9,'한 점에서 원 전체로'),(72.3,'반지름을 줄이면'),(81.5,'두 반원이 포개지는 순간'),(90.25,'오른쪽 한 점을 고정하면'),(94.65,'선분에서 날개 단면으로'),(105.1,'중심을 위로 옮기면'),(110,'유선도 옮길 수 있을까?') ] if t<end)
 header('02    /    GEOMETRY',title)
 R=1+.6*(1-.68*p(66.9,72.3)-.32*p(72.3,78.9))
 center=-.16*p(85.7,89.9)+.19j*p(96.5,103.9)
 if t>81.5:R=abs(1-center)
 if t<66.9:mapping(366,True)
 elif t<81.5:
  eq(348,f'R = {R:.2f}',54,X,281);eq(348,f'1/R = {1/R:.2f}',54,G,738)
 else:
  eq(347,f'c = {center.real:.2f} + {center.imag:.2f}i',52,light)
 m=p(60,65.5)
 for idx,(o,s) in enumerate([((524,655),139),((524,1195),188)]):
  if idx==1:s=139+49*p(72.3,78.9)
  k=m*idx
  z=outline(center,R,k)
  field(o,s,o[1]-235,o[1]+235)
  if t>=81.5 and idx==0:circle(o,s,X,3,.36)
  if t>=94.65 and idx:
   trace(o,s,outline(-.16,1.16,1),M,3,.49)
  if t<81.5:
   for j in range(0,480,20):
    dot(coord(o,s,z[j]),7,X if j<240 else G)
   trace(o,s,z[:241],X,5);trace(o,s,z[240:],G,5)
   j=80+round(126*p(58.2,64.2)+34*p(64.2,66.9)-180*p(66.9,73.8)+92*p(79.5,81.5))
   for l,clr in [(j,X),(480-j,G)]:point(coord(o,s,z[l]),clr,10)
   if idx==1 and t>=78.9:point(coord(o,s,z[j]),Y,12)
   if idx==0:ln(o,coord(o,s,z[j]),X,4,.85);ln(o,coord(o,s,z[-j-1]),G,4,.8)
  else:
   trace(o,s,z,slate,fill=True);trace(o,s,z,light if idx else X,5)
   if not idx:
    q=coord(o,s,center)
    ln(q,coord(o,s,1),G,4);point(q,Y,10)
    txt(q[0]-28,q[1]-36,'c',48,Y,3)
   pin=coord(o,s,z[0]);point(pin,G,12)
   txt(pin[0]-8,pin[1]-55,'2' if idx else '1',42,G,1)
   if idx and 90.25<t<94.65:
    for j,x,n,b in [(240,230,'둥근 앞전',90.4),(0,810,'뾰족한 뒷전',92)]:
     q=coord(o,s,z[j])
     ln((x,1340),q,M,2,p(b,b+.6));txt(x,1372,n,36,light,0,p(b,b+.6))
  c.restore()
  txt(97,o[1]-180,'w' if idx else 'z',47,M,3)
 if t<66.9:eq(929,'w = z + 1/z',47,Y)
 elif t<81.5:
  eq(928,f'R + 1/R = {R+1/R:.2f}',42,X,275);eq(928,f'R − 1/R = {R-1/R:.2f}',42,G,775)
  if t>=78.9:eq(1477,'−2  ≤  w  ≤  2',45,light)
 else:eq(928,'R = |1 − c|',46,Y)
# Exterior streamlines, in cylinder coordinates. The radial minimum occurs at x=0.
@cache(16)
def streams(center,g):
 R=abs(1-center)
 levels=np.array([.003,.029,.102,.227,.40,.61,.85,1.12,1.42,1.76,2.14,2.54])
 psi=np.r_[-levels[::-1],levels][:,None]
 lo=np.full_like(psi,R);hi=lo+5
 for _ in range(45):
  r=(lo+hi)/2
  mask=r-R**2/r<abs(psi-g*np.log(r/R))
  lo=np.where(mask,r,lo);hi=np.where(mask,hi,r)
 u=np.linspace(-2.35,2.35,321);r=hi+u*u
 y=(psi-g*np.log(r/R))/(1-(R/r)**2)
 z=np.sign(u)*np.sqrt(np.maximum(0,r*r-y*y))+1j*y
 return z+center,1-(R/z)**2+1j*g/z,psi
@cache(22)
def flow_data(center,g,m):
 z,V,_=streams(center,g)
 A=z+m/z; v=abs(V/(1-m/z**2))
 dt=abs(np.diff(A))*2/(v[:,1:]+v[:,:-1])
 times=np.cumsum(np.pad(dt,((0,0),(1,0))),axis=1)
 times-=times[:,160:161].copy()
 return A,times
def exit_path(g):
 r=R0+np.linspace(0,2,280)**2
 y=np.r_[-g/2,-g*np.log(r[1:]/R0)/(1-(R0/r[1:])**2)]
 z=C+np.sqrt(r*r-y*y)+1j*y
 return z+1/z
def flow(o,s,height,center,g,m,t,focus=0,alpha=1,special=False,vector=False):
 if alpha<=0:return
 top=o[1]-height/2;bottom=top+height
 o=(o[0]-focus*s,o[1])
 c.save();c.rectangle(52,top,944,height);c.clip()
 # Same streamfunction levels in the cylinder plane and in the image plane.
 A,T=flow_data(center,g,m)
 for j,(z,tm) in enumerate(zip(A,T)):
  if (z.imag.min()*s>height/2 or z.imag.max()*s<-height/2):continue
  strong=j==15
  color=Y if strong else '5495BD'
  trace(o,s,z,color,4 if strong else 2.4,alpha*(.97 if strong else .74))
  q=(t*1.11+j*.517)%1.32+1.32*np.arange(-9,10)
  q=q[(q>tm[0]+.19)&(q<tm[-1])]
  pos=np.interp(q,tm,z)
  tail=np.interp(q-.103,tm,z)
  for a,b in zip(pos,tail):
   xy=coord(o,s,a)
   if 30<xy[0]<1020 and top-10<xy[1]<bottom+10:
    ln(coord(o,s,b),xy,color,5,alpha*.79)
    dot(xy,6 if strong else 4.5,Y if strong else cyan,alpha)
 if vector:
  for i in [8,15]:
   zz=A[i]
   for h in [-2.05,-.65,.65,2.05]:
    q=zz[np.argmin(abs(zz.real-h))]
    arrow(coord(o,s,q),coord(o,s,q+.36*np.conj(1-1/q**2)),G,5)
 z=outline(center,abs(1-center),m)
 trace(o,s,z,slate,fill=True);trace(o,s,z,light,5)
 if special:
  edge=exit_path(g)
  trace(o,s,edge,Y,5)
  point(coord(o,s,2),G,9)
  point(coord(o,s,edge[0]),Y,8)
  if focus:
   # Surface motion from the cusp up to the rear stagnation point.
   ang=np.linspace(np.angle(1-C),-asin(g/(2*R0)),160)
   b=C+R0*np.exp(1j*ang);curve=b+1/b
   trace(o,s,curve,warm,7)
   if g<.37:
    dot(coord(o,s,curve[round(159*((t*1.28)%1))]),8,warm)
 c.restore()
def opening(t):
 header('00    /    POTENTIAL FLOW','복소함수로 날개를 만들 수 있을까?' if t<12.85 else '이상적인 유체의 흐름' if t<19.25 else '속도와 경로를 하나의 함수로')
 center=C*(p(4.15,6.7)-p(11.5,12.85))
 m=p(5.8,9)-p(11.5,12.85)
 g=.38*(p(8.3,10.1)-p(11.5,12.85))
 if t<12.85:
  mapping(390,False,p(4.15,5.7))
  if t<4.15:
   htext(392,'유입 속도',36,M,428)
   eq(392,'U',49,light,555);arrow((629,392),(749,392),Y,6)
 elif t<19.25:eq(385,'∇ × v = 0',63,light,a=p(15.8,16.8))
 elif t<23.75:eq(385,'∇²φ = 0',69,G)
 else:eq(385,'F(z) = φ + iψ',66,light)
 flow((524,905),240-45*m,814,center,g,m,t,vector=21<t<28.3)
 if t<12.85:
  if 9<t<11.5:
   arrow((520,825),(520,825-196*p(9,11)),G,8);txt(580,647,'L′',53,G,3,p(9,10))
  htext(1416,'원통 주위의 유선' if t<6.6 else '날개 주위의 유선',42,Y)
 elif t<19.25:
  for j,s in enumerate(['비점성','비압축성','비회전']):
   htext(1416,s,41,Y,245+279*j,a=p(12.85+1.75*j,13.65+1.75*j))
 else:
  htext(1410,'속도   v = ∇φ',42,G,292)
  htext(1410,'유선   ψ = 일정',41,Y,745,a=p(24,25))
def transform(t,end=False):
 header('05    /    CONFORMAL MAP' if end else '03    /    CONFORMAL MAP',
        '원통에서 날개로' if end else '유선도 함께 옮길 수 있을까?')
 if t<109.6 or end:mapping(375)
 elif t<114.4:eq(375,'∇²φ = 0    →    ∇²Φ = 0',53,light)
 else:eq(375,'ψ = const.',55,Y)
 g=.38 if end else 0
 u=p(171,177.7) if end else p(118.9,123.25)
 m=u if t>=114.4 else 1-p(110,113.5)
 flow((524,676),146,460,C,g,0,t,alpha=p(105.1,107.1))
 flow((524,1206),146+45*m,460,C,g,m,t)
 if 109.6<t<114.4:htext(941,'원 바깥에서의 등각사상',36,M)
 else:eq(941,'w = z + a²/z' if not end else 'z   →   w',44,G)
 box(91,488,72,66,B,.94);txt(91,488,'z',48,W,3)
 label='w' if m>.98 else 'z' if m<.02 else 'z  →  w'
 box(91 if len(label)==1 else 150,1024,72 if len(label)==1 else 192,66,B,.94);txt(91 if len(label)==1 else 150,1024,label,45,W,3)
 if end:htext(1491,'같은 유선에 대응하는 두 곡선',35,Y)
 elif 119.5<=t<=123.5:
  # Paired markers denote corresponding points, not equal particle travel times.
  z=streams(C,g)[0][15,round(122+76*u)]
  for o,s,q in [((524,676),146,z),((524,1206),146+45*m,z+m/z)]:point(coord(o,s,q),G,12)
def circulation(t):
 header('04    /    CIRCULATION','순환을 더하면' if t<132.45 else '뒷전의 흐름을 따라가면' if t<141.45 else '쿠타 조건')
 g=.38*(.21*p(128.45,132.45)+.79*p(136.9,141.3))
 if t<132.45:
  eq(379,'Γ > 0',60,G)
  flow((524,726),161,560,C,g,0,t)
  for k in range(3):
   angle=t*1.9+tau*k/3
   o=(524+161*C.real,726-161*C.imag)
   circle(o,221,G,5,1,angle,angle+1.05)
   arrow(coord(o,221,np.exp(-1j*(angle+1.05))),coord(o,221,np.exp(-1j*(angle+1.17))),G,5)
  htext(1050,'시계 방향 순환을 양으로 정의',35,M)
  flow((524,1277),193,326,C,g,1,t)
 else:
  eq(366,'Γ / Γ',53,G,408);eq(386,'K',30,G,478);eq(366,f'=  {g/.38:.2f}',53,G,601)
  flow((524,641),193,396,C,g,1,t,special=True)
  z=(524+386,641)
  circle(z,51,G,3,.8)
  ln((z[0]-40,680),(384,938),G,2,.52);ln((z[0]+43,678),(966,938),G,2,.52)
  htext(887,'뒷전 확대',35,light,236)
  scale=ler(1080,4050,p(132.45,135.8))
  flow((524,1145),scale,414,C,g,1,t,focus=2-.11*193/scale,special=True)
  if t<141.45:
   dot((190,1438),10,G);htext(1438,'뒷전',36,G,255)
   dot((498,1438),10,Y);htext(1438,'유선이 떠나는 점',36,Y,675)
  else:htext(1438,'뒷전에서 유한한 속도',41,Y)
@cache(100)
def sample(x,sign):
 z=C+R0*np.exp(1j*sign*np.linspace(.23,2.89,8000))
 z=z[abs((z+1/z).real-x).argmin()]
 v=abs((1-(R0/(z-C))**2+.38j/(z-C))/(1-1/z**2))
 return z+1/z,v
def lift(t):
 header('04    /    LIFT','속력과 압력의 차이' if t<150.05 else '쿠타–주코프스키 정리' if t<159.8 else '이상 유동이 설명하는 범위')
 # Vary U and the Kutta circulation together; dimensionless streamlines stay fixed.
 k=p(156.9,158.7)-p(159.8,161.6)
 U=1+.34*k
 phase=t+.34*(max(t-157.8,0)-max(t-160.7,0))
 if t<150.05:eq(364,'p + ρV²/2 = const.',57,G)
 else:eq(364,'L′ = ρ U Γ',73,light)
 o=(524,804)
 flow(o,196,668,C,.38,1,phase)
 if t>=148:
  arrow((520,708),(520,708-119*U*U*p(148,149.85)),G,8)
  txt(579,707-120*U*U,'L′',49,G,3,p(148.4,149.4))
 if t<150.05:
  x=round(-.95+1.31*p(143.6,148),2)
  a,b=[sample(x,i)[0] for i in (1,-1)]
  ln(coord(o,196,a),coord(o,196,b),M,3,.9,dash=True)
  for j,(sg,color) in enumerate([(1,cyan),(-1,warm)]):
   pos,v=sample(x,sg)
   point(coord(o,196,pos),color,10)
   y=1272+129*j
   txt(145,y,['윗면','아랫면'][j],36,color)
   ln((249,y),(249+205*v,y),color,19)
   txt(697,y,f'{v:.2f} U',39,color,1)
   txt(872,y,'저압' if j==0 else '고압',37,color,0,p(146.8,147.6))
 elif t<159.8:
  for j,(name,sym,val) in enumerate([('밀도','ρ',1),('유입 속도','U',U),('순환','Γ',U),('양력','L′',U*U)]):
   y=1194+j*92
   color=G if j==3 else Y
   txt(159,y,name,35,W);txt(305,y,sym,43,color,3)
   ln((377,y),(377+281*val,y),color,12,p(150.05+1.44*j,150.85+1.44*j))
   if t>=156.9:txt(938,y,f'×{val:.2f}',31,W,1)
 else:
  htext(1222,'2차원  ·  정상  ·  비압축성',39,M)
  htext(1340,'점성과 난류 효과 제외',40,light)
  htext(1447,'유선과 단위 길이당 양력',38,Y,a=p(165.4,167))
def frame(t):
 clock.set_value(t)
 ink(B);c.paint()
 if t<28.3:opening(t)
 elif t<58.2:vectors(t)
 elif t<105.1:diagram(t)
 elif t<128.45:transform(t)
 elif t<143.6:circulation(t)
 elif t<169.4:lift(t)
 else:transform(t,True)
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
class JoukowskiShort:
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
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(work/'edited.wav'),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(root/'exports/complexflow02.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([2,25,48,57.6,63,80,89.6,103.8,121.5,140.5,147.9,178])
 else:JoukowskiShort().render()

