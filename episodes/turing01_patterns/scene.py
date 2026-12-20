"""Turing short. Layout and Manim camera primitives shared with complex_flow02."""
import sys,subprocess,json,av,cairo
from pathlib import Path
from math import *
import numpy as np
from PIL import Image
from model import N,L,field,peaks,star,sigma,work
from prepare import here,root,src,prepare
from episodes.complex_flow02.scene import (W,G,X,Y,M,D,B,c,buf,clock,cache,ink,font,txt,path,ln,dot,point,arrow,
 clamp,ease,ler,mix,box,circle,p,htext,eq,header,light,slate,warm)
prepare()
subs=json.loads((here/'timing.json').read_text(encoding='utf8'))['captions_ms']
U,V=Y,X
sims=[field(i)[0] for i in (5,7,12)]
u=sims[0]
diff=field(5,'diff')[0]
react,vals=field(5,'react')
def surface(ar):
 ar=np.ascontiguousarray(ar,dtype='uint8')
 return cairo.ImageSurface.create_for_data(ar,cairo.FORMAT_RGB24,ar.shape[1],ar.shape[0])
def palette(stops):
 return np.array([[*bytes.fromhex(s)[::-1],255] for s in stops],float)
def ramp(x,stops):
 return np.stack([np.interp(x,np.linspace(0,1,len(stops)),z) for z in palette(stops).T],axis=-1).astype('uint8')
def image(im,x,y,w,h=None,a=1,zoom=1):
 if h is None:h=w
 c.save();c.rectangle(x-w/2,y-h/2,w,h);c.clip()
 s=max(w/im.get_width(),h/im.get_height())*zoom
 c.translate(x,y);c.scale(s,s);c.set_source_surface(im,-im.get_width()/2,-im.get_height()/2)
 pat=c.get_source();pat.set_extend(cairo.EXTEND_PAD);pat.set_filter(cairo.FILTER_GOOD)
 c.paint_with_alpha(a);c.restore()
# Fixed nonlinear color transfer, symmetric close to u=1.
lut=ramp(np.clip(.42+.54*np.arcsinh((np.linspace(0,3.5,8192)-1)*48)/5.25,0,1),
 ['070f20','0d2440','174465','206b80','39b7b1','98ead1','ffe5a1','fff9e9'])
def heat(a,x,y,w,h=None,alpha=1,zoom=1):
 image(surface(lut[np.clip(a*2340,0,8191).astype(int)]),x,y,w,h,alpha,zoom)
def at(ar,r):
 z=clamp(r)*(len(ar)-1);i=min(int(z),len(ar)-2)
 return ler(ar[i],ar[i+1],z-i)
def measure(x,q,y,a=1,col=G):
 ln((x,y),(ler(x,q,a),y),col,4,a)
 for xx in (x,ler(x,q,a)):ln((xx,y-15),(xx,y+15),col,4,a)
def plot(x,y,w,h,data,color,a=1,r=1):
 z=np.linspace(x,x+w,len(data));j=max(2,round(len(z)*r))
 path(list(zip(z[:j],(y-h*np.array(data))[:j])),color,5,a)
def grid(x,y,w,h,m,n):
 for xx in np.linspace(x,x+w,m+1):ln((xx,y),(xx,y+h),D,2,.48)
 for yy in np.linspace(y,y+h,n+1):ln((x,yy),(x+w,yy),D,2,.48)
@cache(None)
def natural(i):
 # Original mathematical illustrations, not samples of the solver.
 y,x=np.mgrid[-250:250,-640:640]
 rng=np.random.default_rng(70)
 if i==0:
  z=x+.36*y+57*np.sin(y/138+x/226)+14*np.cos(x/58-y/82)
  q=np.cos(z/19+np.arctan2(y+45,x+214)*2)+.28*np.sin(x/64+y/127)
  v=np.clip(.5+q*8,0,1)
  colors=['111722','ede5cf']
 elif i==1:
  v=np.ones(x.shape)
  for j in range(-2,3):
   for k in range(-5,6):
    xx=x-(k*151+j%2*73+rng.uniform(-20,20));yy=y-(j*136+rng.uniform(-20,20))
    r=np.hypot(xx,yy*1.13);th=np.arctan2(yy,xx)+rng.random()*6
    rad=r+5*np.sin(th*3)+3*np.cos(th*6)
    v=np.minimum(v,np.where(rad<40,.64,1.))
    v=np.minimum(v,np.clip((abs(rad-44)-10-8*np.sin(4*th)-6*np.sin(7*th))*2,0,1))
  colors=['151927','8c532a','e7b26d']
 else:
  xx=x+.32*y+21*np.cos(y/69+x/131);yy=y+13*np.sin(x/74)
  r=np.hypot(xx,yy*1.34)
  z=r+.1*x+8*np.sin(y/62+x/123)+4*np.arctan2(yy,xx)+4*np.arctan2(yy+98,xx-136)-4*np.arctan2(yy-112,xx+152)
  v=np.clip(.5+4*np.cos(z/4),0,1)
  colors=['0c1b2c','95decd']
 return surface(ramp(v*(.97+.03*rng.normal(size=x.shape)),colors))
def intro(t):
 header('01    /    PATTERNS','모양은 달라도 간격은 비슷하다')
 for j,(name,col) in enumerate(zip(['얼룩말','표범','지문'],[light,G,Y])):
  y=486+j*393
  a=.28+.72*p(.1+j*1.45,1+j*1.45)
  image(natural(j),524,y,886,287,a,1.02+.09*p(0,15))
  box(174,y-100,186,87,B,.89);txt(174,y-100,name,36,col)
  if t>5.5:
   v=p(5.5+j*1.45,6.6+j*1.45)
   box(524,y+109,886,69,B,.72*v)
   for m in range(3):
    w=[84,101,19][j];x=534+(m-1.5)*w
    measure(x,x+w,y+109,v)
  if t>11.35:
   box(524,y,886,289,B,.63*p(11.35,12.2))
 if t>11.35:
  a=p(11.35,12.2);box(524,879,900,202,B,a)
  htext(879,'같은 연산으로 만들 수 있을까?',54,light,a=a)
def tiles(t):
 header('02    /    DIFFUSION','한 칸과 이웃한 네 칸' if t>=26.5 else '한 칸에 담긴 두 농도')
 z=.28+.72*p(16.5,18.6);step=152;cy=748
 base=u[0,78:83,78:83].copy()
 b=np.random.default_rng(5).uniform(-.05,.05,(2,N,N))[1,78:83,78:83]+1
 q=p(22.9,26.1);focus=p(26.5,27.45)
 mid=base[2,2];avg=(base[1,2]+base[3,2]+base[2,1]+base[2,3])/4
 done=p(33,36.8)
 for j in range(5):
  for i in range(5):
   x=524+(i-2)*step;y=cy+(j-2)*step
   d=abs(i-2)+abs(j-2);a=clamp(5*z-d)
   val=1+(base[j,i]-1)*q
   if d==0:val=ler(val,(mid+avg)/2,done)
   col=G if not d else U
   box(x,y,148,148,'1a344b',a)
   box(x,y,148,148,col,(.19 if d==1 else .34 if not d else 0)*focus)
   if t>19:
    txt(x,y-27*(1-focus),f'{val:.3f}',37,col if not d else U,1,p(19,20.7)*(1-.7*focus*(d>1)))
    txt(x,y+30,f'{1+(b[j,i]-1)*q:.3f}',37,V,1,p(20.7,22)*(1-focus))
 if t<26.5:
  htext(1250,'첫 번째 물질',39,U,315,a=p(19,20.5));htext(1250,'두 번째 물질',39,V,732,a=p(20.5,22))
  eq(1390,'1  ±  0.05',61,G,a=p(23,25))
 else:
  for j,(dx,dy) in enumerate([(0,-1),(0,1),(-1,0),(1,0)]):
   circle((524+dx*step,cy+dy*step),68,U,3,p(27+j*.34,27.5+j*.34))
  htext(1212,'이웃 평균       중심 농도',36,M,a=p(27.6,29))
  eq(1315,f'{avg:.3f}   −   {mid:.3f}',60,light,a=p(29,30.7))
  if t<32.85:eq(1432,f'≈  −{mid-avg:.3f}',58,G,a=p(30.7,31.8))
  else:eq(1432,f'{mid:.4f}  −  0.5 × {mid-avg:.4f}  ≈  {(mid+avg)/2:.4f}',47,G)
def diffuse(t):
 header('02    /    DIFFUSION','농도 차이가 줄어드는 과정')
 r=p(38.9,42.25);s=p(42.35,45.4)
 w=ler(768,590,s)
 heat(at(diff,r),524,730-70*s,w,zoom=1+7*(1-p(38.65,39.8)))
 htext(730+w/2+67-70*s,'첫 번째 물질의 농도',36,U)
 if t<42.35:
  htext(1345,'농도 표준편차',40,M,342)
  txt(730,1345,f'{at(diff,r).std():.4f}',57,G,1)
 else:
  eq(1160,'4 ( ū − u ) / h²   →   ∇²u',58,light,a=p(42.35,44.4))
  htext(1256,'격자 간격 h → 0',36,M,a=s)
  eq(1398,'∂u / ∂t  =  D ∇²u',74,G,a=p(45,47))

def reaction(t):
 header('03    /    REACTION','제자리에서만 일어나는 반응' if t<75.2 else '두 농도가 1로 돌아오는 이유')
 if t<57.7:
  heat(u[0],524,735,758,zoom=1+13*p(49,53))
  for j,(key,col,val) in enumerate(zip('uv',[U,V],vals[0])):
   x=314+j*420
   htext(1220,['첫 번째 물질','두 번째 물질'][j],37,col,x)
   eq(1346,f'{key}  =  {val:.3f}',60,col,x,p(54.35+j,55.5+j))
  circle((548,759),41,G,5,p(51,53))
  return
 if t<66.55:
  f=1+.5*p(62.35,64.15);g=1+1.25*p(64.25,66.45)
  htext(403,'첫 번째 물질의 생성 속도',44,M)
  eq(628,'u²',104,U);ln((424,710),(624,710),light,5);eq(778,'v',102,V,a=p(59.5,61.2))
  for j,(name,val,col) in enumerate(zip(['u','v','u² / v'],[f,g,f*f/g],[U,V,G])):
   y=1010+154*j
   eq(y,name,54,col,168)
   ln((300,y),(735,y),D,19)
   ln((300,y),(300+val*190,y),col,19,p(59.5+j*.75,60.6+j*.75))
   txt(872,y,f'{val:.2f}',54,col,1)
  return
 s=p(75.2,77.2)
 for i,(col,key) in enumerate(zip([U,V],'uv')):
  y=ler(560,454,s)+i*ler(252,157,s)
  eq(y,'d'+key+' / dt   =',61,col,293,p(70.4+i*1.9,72.1+i*1.9))
  eq(y,['u² / v','2u²'][i],70,light,589)
  eq(y,['−   u','−  2v'][i],67,warm,803,p(70.4+i*1.9,72.1+i*1.9))
 if t<75.2:
  htext(403,'생성',39,light,589);htext(403,'감소',39,warm,803,a=p(70.4,71.4))
  q=1+.45*sin((t-66.55)*1.18)
  eq(1095,f'u  =  {q:.2f}',62,U)
  eq(1265,f'2u²  =  {2*q*q:.2f}',66,V)
 elif t<81.9:
  eq(822,'u  =  v  =  1',72,G,a=s)
  for j,col in enumerate([U,V]):
   a=p(77.25+j*1.6,78.55+j*1.6)
   eq(1000+147*j,['1  −  1  =  0','2  −  2  =  0'][j],67,col,a=a)
  htext(1360,'평형 상태',49,G,a=p(79.8,81.3))
 else:
  r=clamp((t-82.25)/6.24);v=at(vals,r)
  for j,col in enumerate([U,V]):
   eq(817,f'{"uv"[j]}  =  {v[j]:.4f}',53,col,317+j*420)
  grid(143,959,805,392,7,4);ln((143,1155),(948,1155),M,3)
  txt(95,1155,'1',42,light,1)
  for j,col in enumerate([U,V]):
   plot(143,1155,805,2760,vals[:,j]-1,col,r=r)
   point((143+805*r,1155-2760*(v[j]-1)),col,8)
  htext(1420,'시간',34,M,896)
def both(t):
 header('04    /    REACTION + DIFFUSION','두 연산을 함께 적용하면?' if t<103.9 else '얼룩에서 문양으로' if t<112.7 else '왜 하필 이 간격일까?')
 if t<97.6:
  heat(u[0],524,513,348)
  htext(747,'같은 초기 농도',38,light)
  for i,(col,name,ar) in enumerate([(U,'확산',diff),(V,'반응',react)]):
   x=296+i*456
   r=p(89+i*.85,91+i*.85)
   heat(at(ar,r),x,1100,348)
   arrow((ler(524,x,.32),811),(x,894),col,4)
   htext(1345,name,42,col,x)
  htext(1460,'확산  +  반응',48,G,a=p(92.5,94.8))
  return
 a=p(103.9,105.2)
 for i,(key,col) in enumerate(zip('uv',[U,V])):
  y=ler(485,369,a)+i*ler(169,118,a)
  eq(y,'∂'+key+' / ∂t  =',53,col,233)
  eq(y,['u² / v − u','2u² − 2v'][i],53,light,520)
  eq(y,['+   ∇²u','+ 20∇²v'][i],54,G,817,p(97.65+i*.6,98.8+i*.6))
 if t<103.9:
  eq(852,'Dᵤ  =  1          Dᵥ  =  20',58,G,a=p(99,101))
  heat(u[0],524,1192,500)
 else:
  tm=np.interp(t,[103.9,104.5,107,109.7,112.5],[0,5,19,32,80])
  w=ler(500,774,a);y=ler(1192,972,a)
  heat(at(u,tm/80),524,y,w)
  htext(1443,'모형 시간',33,M,290,a=a);txt(455,1443,f'{tm:04.1f}',42,W,1,a)
  for i in range(205):box(615+i*1.36,1443,2,19,bytes(lut[i*34,:3][::-1]).hex(),a)
  txt(576,1443,'0',35,M,1,a);txt(928,1443,'3',35,M,1,a)
  if t>111.9:
   x1,x2=[(524+(xx+.5-80)*w/160,y+(yy+.5-80)*w/160) for xx,yy in ((90,74),(103,89))]
   for xy in (x1,x2):
    circle(xy,27,B,10,p(111.9,112.6));circle(xy,27,G,5,p(111.9,112.6))
   ln(x1,mix(x1,x2,p(112.7,113.9)),B,12)
   ln(x1,mix(x1,x2,p(112.7,113.9)),G,5)
   dot((716,960),33,B,p(113.1,114));txt(716,960,'?',51,G,1,p(113.1,114))
def waves(t):
 header('05    /    WAVELENGTH','복잡한 얼룩을 파동으로 나누면' if t<121.6 else '봉우리 사이의 거리, 파장' if t<124.7 else '어떤 파동이 자랄까?')
 # Projection onto horizontal modes (ky=0)
 avg=u[0].mean(axis=0)-1;spec=np.fft.rfft(avg)
 f=p(124.7,126.6)
 if t<124.7:
  heat(u[0],524,435,848,207)
  r=p(115.4,117.7)
  x=100+848*r
  ln((x,331),(x,538),G,4)
  plot(100,689,848,11600,avg,Y,r=r)
  htext(571,'세로 평균의 변동',31,M)
  htext(847,'가로 방향의 파동 성분 중 세 가지',36,M,a=p(117.5,118.6))
 else:
  htext(363,'같은 초기 진폭으로 비교',37,M)
  eq(471,'A(t)  =  A(0) e',58,light,490)
  eq(439,'σt',43,G,679)
  htext(607,'파장',36,M,151);htext(607,'시간에 따른 진폭 변화',35,M,508);htext(607,'성장률',36,M,888)
 for j,(k,col) in enumerate(zip([14,8,4],[X,G,Y])):
  a=p(117.65+j*.85,118.75+j*.85)
  y=ler(976+207*j,777+269*j,f)
  w=L/k;g=sigma(w)
  txt(148,y,f'{w:g}',45,col,1,a)
  x=232;span=564;z=np.linspace(0,42,481)
  phase=np.angle(spec[k])
  # Starting amplitude normalised to compare eigenmodes.
  amp=51*exp(g*3.5*p(126.5,132.35))
  ln((x,y),(x+span,y),D,2,a)
  plot(x,y,span,amp,np.cos(z*tau/w+phase),col,a)
  if t>=124.7:txt(893,y,f'{g:+.2f}',40,col,1,p(128+j,129.5+j))
  if j==1 and 121.6<=t<124.7:
   xx=x+span*w*(2-phase/tau)/42
   measure(xx,xx+span*w/42,y-71,p(121.6,123.2))
   eq(y-120,'λ',45,G,xx+span*w/84,p(122.35,123.35))
 if t>=124.7:htext(1464,'평형 근처의 선형 모드',34,M)

def growth(t):
 header('05    /    WAVELENGTH','성장률이 양수인 파장' if t<140 else '가장 빠르게 자라는 파장')
 x=lambda w:134+(w-5)*43
 y=lambda g:601-494*g
 grid(134,426,860,540,10,4)
 r=p(135.2,137.7)
 box((x(7.16)+x(17.44))/2,696,x(17.44)-x(7.16),540,Y,.11*r)
 ln((134,601),(994,601),M,3)
 htext(354,'성장률',38,M,153);eq(354,'σ',46,M,253)
 for g in (.2,0,-.2,-.4,-.6):
  txt(77,y(g),f'{g:g}',32,M,1)
 for w in (5,10,15,20,25):txt(x(w),1010,str(w),34,M,1)
 htext(1079,'파장',36,M,485);eq(1079,'λ',43,M,559)
 z=np.linspace(5,25,501)
 path(list(zip(x(z),y(sigma(z)))),X,5)
 z=np.linspace(7.16,17.436,200)
 path(list(zip(x(z),y(sigma(z)))),Y,7,r)
 if t<140:
  for w,col,start in [(6,X,132.55),(21,Y,133.7),(10.5,G,136.1)]:
   if t>=start:
    point((x(w),y(sigma(w))),col,10)
    ln((x(w),601),(x(w),y(sigma(w))),col,3,.8)
  eq(1220,'7.16  <  λ  <  17.44',57,Y,a=r)
  for i,(w,col) in enumerate(zip([6,10.5,21],[X,G,Y])):
   a=53*exp(sigma(w)*3*p(132.55+i*.35,138.2))
   plot(85+i*306,1390,265,a,np.cos(np.linspace(0,25*tau/w,180)),col)
 else:
  point((x(star),y(sigma(star))),G)
  eq(392,'λ* ≈ 10.83',47,G,x(star))
  a=p(140,141.9)
  heat(u[-1],524,1310,888,344,a,zoom=2.05)
  px=888*2.05/N
  xy=[(524+(xx+.5-80)*px,1310+(yy+.5-80)*px) for xx,yy in [(90,74),(103,89)]]
  for xy0 in xy:
   circle(xy0,22,B,10,a);circle(xy0,22,G,4,a)
  step=p(141.65,143.35)
  o=mix((x(star),y(sigma(star))),xy[0],step)
  ang=atan2(15,13)*step
  end=(o[0]+star*px*N/L*cos(ang),o[1]+star*px*N/L*sin(ang))
  ln(o,end,B,11,step);ln(o,end,G,5,step)
  box(304,1320,418,158,B,.86*step)
  htext(1285,'두 봉우리 간격',34,M,304,a=step)
  eq(1355,'≈ 10.42',51,G,304,step)
medians=[peaks(ar[-1])[1] for ar in sims]
def dominant(a):
 freq=np.fft.fftfreq(N)*N
 ring=np.rint(np.hypot(freq[:,None],freq[None,:])).astype(int)
 energy=np.bincount(ring.ravel(),abs(np.fft.fft2(a-a.mean())).ravel()**2)
 return L/(1+energy[1:].argmax())
periods=[dominant(ar[-1]) for ar in sims]
def compare(t):
 header('06    /    VARIATION','초기 얼룩만 바꿔 보면')
 r=p(146.2,151.65)
 htext(366,'같은 반응식과 확산 계수' if t<150 else '가장 가까운 봉우리까지의 거리 중앙값',38,M)
 for i,ar in enumerate(sims):
  y=596+345*i
  heat(at(ar,r),549,y,787,291)
  txt(94,y,'ABC'[i],45,[Y,G,X][i],1)
  if t>150:
   a=p(150+i*.55,151+i*.55)
   box(818,y+83,245,112,B,.94*a)
   measure(760,760+medians[i]*787/L,y+61,a)
   txt(815,y+106,f'{medians[i]:.2f}',37,G,1,a)
 htext(1484,'세 문양의 주된 파장   약 10.5',38,G,a=p(151.6,152.7))
def conclusion(t):
 if t<162.3:
  header('07    /    MORPHOGENESIS','앨런 튜링의 질문')
  eq(415,'1952',92,G)
  heat(at(u,p(155.1,161.9)),524,878,852,658)
  eq(1311,'The Chemical Basis',56,light)
  eq(1392,'of Morphogenesis',56,light)
 elif t<168.85:
  header('07    /    MORPHOGENESIS','지문의 능선은 어떻게 생길까?')
  eq(414,'2023',86,G)
  image(natural(2),524,863,879,644,zoom=1+.4*p(162.3,168.5))
  htext(1292,'지문 융선의 배열과 반응–확산',42,Y,a=p(164,165.3))
  eq(1400,'Glover et al.  ·  Cell',45,light,a=p(165.3,166.8))
 else:
  header('08    /    TURING PATTERNS','같은 규칙, 서로 다른 문양')
  r=p(168.85,175.8)
  for i,ar in enumerate(sims):
   y=481+306*i
   heat(at(ar,r),524,y,842,278)
   for j in range(3):
    a=p(173.4+i*.4,175.2+i*.4)
    x=366+j*periods[i]*842/L
    box(x+53,y+91,108,52,B,.86*a)
    measure(x,x+periods[i]*842/L,y+91,a)
  if t<177.55:htext(1374,'주된 파장   약 10.5',49,light,a=p(173,175))
  else:htext(1374,'튜링 패턴',76,G,a=p(177.55,178.12))
def frame(t):
 clock.set_value(t);ink(B);c.paint()
 if t<16.5:intro(t)
 elif t<38.65:tiles(t)
 elif t<48.35:diffuse(t)
 elif t<88.95:reaction(t)
 elif t<115.4:both(t)
 elif t<132.55:waves(t)
 elif t<145.8:growth(t)
 elif t<155.1:compare(t)
 else:conclusion(t)
 ln((85,1543),(959,1543),D,2)
 for a,b,s in subs:
  if a<=t*1000<b:
   rows=s.splitlines()
   for j,line in enumerate(rows):htext(1662+(j-(len(rows)-1)/2)*68,line,48,W,498)
   break
 c.get_target().flush()
def check(times):
 im=Image.new('RGB',(1080,480*ceil(len(times)/4)))
 for j,t in enumerate(times):
  frame(t)
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((270,480)),(j%4*270,j//4*480))
 im.save(work/'preview.jpg',quality=96)
class TuringShort:
 def render(self):
  silent=work/'silent.mp4'
  with av.open(str(silent),'w') as dst:
   st=dst.add_stream('h264_nvenc',rate=30)
   st.width=1080;st.height=1920;st.pix_fmt='yuv420p'
   st.options={'preset':'p5','rc':'vbr','cq':'15','b':'0','bf':'0'}
   st.codec_context.max_b_frames=0
   conv=av.video.reformatter.VideoReformatter()
   for index in range(5400):
    frame((index+.5)/30)
    pic=conv.reformat(av.VideoFrame.from_numpy_buffer(buf,format='bgra'),format='yuv420p')
    pic.pts=index
    for packet in st.encode(pic):dst.mux(packet)
    if index%900==0:print(index,flush=True)
   for packet in st.encode():dst.mux(packet)
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(src),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(root/'exports/turing01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([8,25,32,47,57,64,74,85,96,102,108,114,124,132,138,144,154,161,167,179])
 else:TuringShort().render()

