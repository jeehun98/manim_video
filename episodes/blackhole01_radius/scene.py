"""Vertical film. All animation and caption samples share one 30 fps clock."""
from prepare import here,work,root,src,frames,prepare
from space import sphere,halo,ring
from episodes.complex_flow02.scene import (W,G,X,Y,M,D,B,c,buf,clock,cache,ink,font,txt,path,ln,dot,point,arrow,
 clamp,ease,ler,mix,box,circle,p,htext,eq,header,light,slate,warm)
from math import *
from PIL import Image
import numpy as np,subprocess,sys,av
from scipy.integrate import solve_ivp
subs=prepare()
cx=524
rng=np.random.default_rng(83)
stars=rng.uniform(size=(204,4))
def space(t):
 ink(B);c.paint()
 for a,b,s,k in stars:
  x=(a*1030-t*2.7*(.4+s))%1030
  y=308+b*1190
  dot((x,y),.7+s*1.6,X if k>.52 else light,(.12+.34*k)*sin(b*pi))
def math(y,s,n=62,col=light,x=cx,a=1):htext(y,s,n,col,x,5,a)
def frac(x,y,top,bot,width,n=56,col=light,a=1):
 math(y-.73*n,top,n,col,x,a);math(y+.74*n,bot,n,col,x,a)
 ln((x-width/2,y),(x+width/2,y),col,3,a)
def ruler(x1,x2,y,col=G,a=1):
 ln((x1,y),(x2,y),col,4,a)
 for x in (x1,x2):ln((x,y-17),(x,y+17),col,4,a)
def launch(t):
 header('01    /    ESCAPE','지구가 블랙홀이 되려면?' if t<7 else '어디까지 올라갈까?' if t<20.2 else '탈출에 필요한 최소 속력')
 if t<7:
  q=p(1.1,5.9);r=ler(331,104,q);y=ler(827,778,q)
  halo(cx,y,r,t)
  circle((cx,y),331,M,2,q*.7)
  ruler(cx-r,cx+r,1228)
  htext(1322,'질량은 그대로',45,Y)
  htext(1428,'반지름은 어디까지?',47,G,a=p(4.1,5.3))
  return
 z=p(7,8.35);o=mix((cx,778),(cx,1074),z);r=ler(104,202,z)
 halo(*o,r,t)
 if t<13.5:
  # Unit radius and GM=1. The turning point is at 3R.
  j=clamp((t-8.45)/4.96)
  rr=bound.sol(j*flight)[0]
  col=warm
  high=3 if j>.5 else rr

 else:
  j=clamp((t-13.5)/6.7)
  rr=(1+3.5*j)**(2/3);high=rr
  col=Y

 def loc(dist):return o[0]+r*dist*.33,o[1]-r*dist*sqrt(1-.33**2)
 if t>=8.2:
  ln(loc(1),loc(high),col,4,.8,False,True)
  q=loc(rr)
  if t<13.5 and .04<j<.96:
   v=bound.sol(j*flight)[1];arrow(q,(q[0]+v*28,q[1]-v*80),col)
  if t>=13.5:arrow(q,(q[0]+35/sqrt(rr),q[1]-100/sqrt(rr)),col)
  point(q,col,16)
  if t>=20.2:
   arrow(loc(rr),loc(rr+.76),Y)
   math(424,'r → ∞',56,Y,375)
  htext(1409,'다시 낙하' if t<13.5 else '탈출',43,col,309)
  math(1409,'v < vₑ' if t<13.5 else 'v = vₑ',60,col,703)
def hit(t,y):return y[0]-1
hit.direction=-1;hit.terminal=True
bound=solve_ivp(lambda t,z:[z[1],-1/z[0]**2],[0,14],[1,sqrt(4/3)],events=hit,dense_output=True,rtol=1e-10,atol=1e-12)
flight=bound.t_events[0][0]
def energy(t):
 header('02    /    ENERGY','출발할 때와 무한히 멀어질 때' if t>=33.45 else '에너지는 보존된다')
 if t<33.45:
  s=p(23.1,25.1);x=ler(524,435,s);y=ler(1074,817,s)
  r=ler(202,296,s)
  halo(x,y,r,t)
  htext(380,'공기 저항과 자전은 제외',37,M,a=p(23.1,24.45))
  q=p(28.35,30.5);a=-.65+.25*sin(.53*t)
  end=(x+r*cos(a),y+r*sin(a))
  dot((x,y),43,B,.79*q);eq(y,'M',56,Y,x,q)
  ln((x+39*cos(a),y+39*sin(a)),end,W,5,p(29.4,30.7))
  dot((x+.56*r*cos(a),y+.56*r*sin(a)),32,B,.83*q)
  eq(y+.56*r*sin(a),'R',51,G,x+.56*r*cos(a),p(29.5,30.5))
  point(end,G,13)
  eq(end[1]-44,'m',62,G,end[0]+62,p(30.55,32.15))
  math(1354,'E  =  K  +  U',74,light,a=p(25,27.7))
  return
 if t<44.6:
  s=p(33.45,35.35);x=ler(435,221,s);y=ler(817,784,s);r=ler(296,104,s)
  sphere(x,y,r,t)
  l=p(39.9,44.45)
  a=ler(1,6,p(33.45,35.6)-p(36.1,39.35)+l)
  x0=x+r;xx=x+r*a
  if t<35.35:
   eq(438,'U(r) = −GMm / r',63,warm,a=s);return
  ln((x0,y),(965,y),M,2,.68)
  math(960,'U(r)',44,warm,253)
  eq(960,'r',43,M,955)
  ln((x0,y),(xx,y),G,4)
  point((xx,y),G,13)
  if t>=39.9:arrow((xx,y),(xx+100/sqrt(a),y),Y,6)
  math(438,'U(∞) = 0' if t<39.9 else 'r → ∞      v → 0',60,light,a=s)
  xx0=325;zero=1012
  ln((xx0,zero),(959,zero),M,2,s);ln((xx0,zero-40),(xx0,zero+268),M,2,s)
  math(zero,'0',37,M,273,s)
  z=np.linspace(1,7,140)
  path(list(zip(xx0+(z-1)*104,zero+244/z)),warm,6,s)
  ln((xx,802),(xx,zero+244/a),M,2,s,False,True)
  dot((xx,zero+244/a),11,warm,s)
  math(1417,'U(R)  =  −GMm / R' if t<39.9 else 'U(r)  =  −GMm / r',62,warm,a=p(36,38))
  return
 a=p(44.6,48.35);b=p(50.25,51.75);d=p(53.15,54.75)
 if t<54.8:
  for j,col in enumerate((Y,warm)):
   x=327+394*j
   htext(421,['운동 에너지','위치 에너지'][j],40,col,x)
   box(x,716-(-1)**j*105*a,178,210*a,col,.74)
  ln((112,716),(936,716),M,3)
  math(597,'+',60,W,327,a);math(833,'−',60,W,721,a)
  math(1010,'E = 0',62,G,a=a)
  math(1248,'½',78,Y,172)
  eq(1248,'m',70,G,261,1-d);math(1248,'v²',70,Y,354-60*d)
  math(1248,'−' if b<.5 else '=',69,light,475)
  eq(1193,'GM',67,warm,637+29*d);eq(1193,'m',69,G,742,1-d)
  ln((565,1248),(788,1248),warm,3);eq(1299,'R',65,warm,674)
  math(1248,'= 0',58,W,901,1-b)
  for x,y in [(261,1248),(742,1193)]:
   ln((x-34,y+32),(x+34,y-32),G,5,p(52,53)*(1-d))
  htext(1450,'양변에서 m 약분',37,G,a=p(51,52))
  return
 q=p(54.8,57.2)
 math(474,'v²  =',76,Y,330)
 math(424,'2',63,G,546, q);eq(424,'GM',68,light,653)
 ln((505,474),(763,474),light,4);eq(526,'R',64,G,625)
 math(474,'½',63,G,179,1-q)
 if t<62.25:
  sphere(cx,925,205,t)
  arrow((cx,714),(cx,714-94*p(57.2,58.65)),Y)
  math(1353,'vₑ  =  √(2GM / R)',73,Y,a=p(59.4,61.4))
 else:
  for i,x in enumerate((291,757)):
   sphere(x,1064,142,t)
   yy=920-243*p(62.4,66)
   ln((x,920),(x,yy),Y,4)
   point((x,yy),G,11+14*i)
   eq(yy-58,['m','10m'][i],51,G,x)
   math(1359,'11.2 km/s',49,Y,x)


def shrink(t):
 header('03    /    RADIUS','반지름이 4분의 1이 되면?')
 q=p(66.8,69.75);phase=p(74.75,77.35)-p(77.65,81.6);f=1-.75*q+.75*phase
 o=(cx,636);r=255*f
 sphere(*o,r,t)
 circle(o,255,M,2,.68)
 ruler(cx,cx+r,636,G)
 eq(573,'R' if f>.25 else 'R₀ / 4',49,G,cx+125)
 math(957,'v²  =  2GM / R' if t<69.75 else 'v²  × 4     →     v  × 2',58,light)
 # The moving point is parametrised by the very same radius.
 z=np.linspace(.194,1,180)
 xy=lambda u:(208+683*u,1413-192*(u**-.5-1))
 path([xy(w) for w in z],Y,5)
 ln((206,1067),(206,1413),D,3);ln((206,1413),(940,1413),M,2)
 for g,label in [(1,'R₀'),(.25,'R₀ / 4')]:
  x,y=xy(g)
  ln((x,y),(x,1413),M,2,.8,False,True)
  ln((206,y),(x,y),M,2,.64,False,True)
  math(1473,label,40,M,x)
  math(y,f'{11.2/sqrt(g):.1f}',41,W,132)
  circle((x,y),9,Y,3)
 math(1084,'v  (km/s)',39,M,207)
 g=f
 point(xy(g),G)
 math(1145,f'{11.2/sqrt(g):.1f} km/s',57,G,729)
def substitute(t):
 header('04    /    LIGHT SPEED','탈출 속도에 빛의 속도를 넣으면?')
 q=p(84.6,87);b=p(88.65,90.9);d=p(91,94.3)
 halo(cx,702,222,t)
 for j in range(4):
  r=223+((t-83.6)*112+j*43)%172
  circle((cx,702),r,G,2.5,(395-r)/215*q)
 math(349,'c  ≈  300,000 km/s',49,G,a=q)
 y=1195
 math(y,'v²' if q<.5 else 'c²',82,Y if q<.5 else G,301,1-d if q<.5 else 0)
 if q>=.5:math(y+62*d+107*sin(pi*d),'c²',82,G,301+334*d)
 math(y,'=',70,light,451)
 eq(y-62*(1-b+d),'2GM',74,light,634)
 ln((508,y),(766,y),light,4,1-b+d)
 eq(y+63*(1-b)+93*sin(pi*b),'R',75,G,636-432*b+94*d)

 if t<95.4:htext(1426,'양변에 R 곱하기' if t<91 else '양변을 c²으로 나누기',39,M,a=p(88.65,89.8))
 else:htext(1426,'뉴턴 역학에서 얻은 길이',41,X)
def horizon(t):
 header('05    /    EVENT HORIZON','빛도 빠져나오지 못하는 경계' if t>=111.35 else '같은 길이, 두 가지 계산')
 a=p(99,104.6);q=p(102.6,109.7);s=p(110.35,112.7)
 # Shell and equatorial section in a rotating orthographic view.
 x=524;y=ler(782,821,s);r=ler(227,254,s)
 tilt=.29+.21*sin((t-100)*.54);rot=-.23+.13*sin(t*.53)
 if t<111.35:
  htext(371,'뉴턴 역학',39,X,282)
  htext(371,'일반상대론',39,G,760,a=p(102.6,104.3))
  eq(459,'2GM / c²',51,X,282)
  eq(459,'2GM / c²',51,G,760,p(107.5,109.9))
  math(459,'=',62,light,524,p(109,110.3))
 for front in (False,True):
  if front:
   sphere(x,y,r,t,2)
   circle((x,y),r,G,4,.51+.4*q)
  for j in range(13):
   # Equatorial spatial embedding z=2 Rs sqrt(r/Rs-1), viewed obliquely.
   f=j/12
   rad=r*(1+.98*f*f)
   depth=125*(1-f)*a
   ring(x,y+depth,rad,tilt,rot,front,X if j>2 else G,(.66-.031*j)*a*(1-s),2.3)
  for v in np.linspace(0,pi,23)+(0 if front else pi):
   v+=.065*sin(t)
   pts=[]
   for f in np.linspace(0,1,25):
    rad=r*(1+.98*f*f)
    i=rad*cos(v);j=rad*sin(v)*sin(tilt)
    pts.append((x+i*cos(rot)-j*sin(rot),y+125*(1-f)*a+i*sin(rot)+j*cos(rot)))
   path(pts,X,1.7,.4*a*(1-s))
 if t>=111.35:
  # A rotating cage of projected great circles reveals the spherical boundary.
  for j in range(9):
   phi=t*.33+j*pi/9
   u=np.linspace(0,tau,129)
   xx=r*sin(phi)*np.sin(u)
   yy=r*(cos(tilt)*np.cos(u)-sin(tilt)*cos(phi)*np.sin(u))
   path(list(zip(x+xx,y+yy)),X,2,.21*s)
  for j in range(-3,4):
   lat=j*pi/8
   for front in (False,True):
    ring(x,y+r*sin(lat)*cos(tilt),r*cos(lat),tilt,0,front,X,.24*s,2)
 if t<111.35:
  htext(1285,'빛의 경로는 어떻게 될까?' if t<102.6 else '회전 없음  ·  전하 없음',45,M)
  htext(1415,'사건의 지평선',52,G,a=p(105,106.9))
 else:
  eq(412,'Rₛ  =  2GM / c²',69,G)
  if t<114.55:
   ruler(x,x+r,y);eq(y-60,'Rₛ',57,G,x+r/2)
   htext(1311,'슈바르츠실트 반지름',51,light)
  else:
   # Outgoing null rays in ingoing Painlevé–Gullstrand coordinates.
   u=clamp((t-114.7)/6)
   for j,(i,col) in enumerate([(0.78,warm),(1.,G),(1.23,Y)]):
    ang=[-2.6,-pi/2,.25][j]
    def pos(radius):return x+r*radius*cos(ang),y+r*radius*sin(ang)
    trail=[pos(i)]
    h=2.1/120
    for k in range(int(120*u)):
     mid=max(.006,i+h*(1-i**-.5)*.5)
     i=max(.006,i+h*(1-mid**-.5))
     trail.append(pos(i))
    dot(trail[0],6,col)
    path(trail,col,5)
    point(trail[-1],col,11)
   for j,(label,col) in enumerate([('안쪽',warm),('경계',G),('바깥쪽',Y)]):
    htext(1251,label,37,col,232+j*292)
    htext(1336,['중심으로','경계 유지','멀어짐'][j],40,light,232+j*292)
   htext(1454,'바깥을 향해 쏜 빛의 경로',37,M)
def earth_size(t):
 header('06    /    EARTH','지구의 질량을 한곳에 모으면')
 q=p(121.6,128.95)
 z=p(128.95,131.5)
 km=6371*(8.87e-6/6371)**q
 x=524;y=799
 r=ler(318,114,q)+68*z
 if t<128.95:
  halo(x,y,r,t)
 else:
  sphere(x,y,r,t,2)
  circle((x,y),r,G,4)
 if t<128.95:
  eq(382,'M  ≈  5.97 × 10²⁴ kg',53,light)
  for j in range(9):
   xx=130+98*j
   ln((xx,1241),(xx,1265),M,2)
  ln((130,1253),(914,1253),D,3)
  point((130+784*q,1253),Y,10)
  htext(1174,'반지름  ·  로그 눈금',36,M)
  val=f'{km:,.1f} km' if km>=1 else f'{km*1000:.2f} m' if km>.0001 else f'{km*1e6:.1f} mm'
  math(1357,val,62,Y)
  math(1465,'Rₛ ≈ 8.9 mm',51,G,a=p(123.6,125.55))
 else:
  htext(411,'지름 약 1.8 cm',62,light)
  ruler(x-r,x+r,y)
  for xx in (x-r,x+r):ln((xx,y+15),(xx,1203),G,2,.8,False,True)
  step=2*r/17.74
  for j in range(-9,31):
   xx=x-r+j*step
   if not 50<xx<995:continue
   ln((xx,1212),(xx,1212+(69 if j%10==0 else 44 if j%5==0 else 23)),light,3)
   if j%10==0 and j<=20:math(1341,str(j),44,light,xx)
  ln((50,1212),(995,1212),M,3)
  math(1451,'Rₛ ≈ 8.9 mm',57,G)
  math(1339,'mm',36,M,917)
def sun(t):
 header('07    /    SUN','질량이 33만 배라면?')
 z=p(134.1,136.45);q=p(139.5,144.8)
 if t<135.25:sphere(cx,808,182*(1-p(134.1,135.25)),t,2)
 if z>.01:halo(cx,808,272*z,t,1)
 math(386,'Rₛ  =  (2G / c²) M',62,G,a=z)
 if t<139.5:htext(1358,'질량에 정비례',48,G,a=p(136.3,138.65))
 else:
  math(1276,'8.9 mm  ×  330,000',57,light,a=p(139.5,141.65))
  math(1412,'≈  3 km',77,G,a=p(143.6,146.4))
def compact(t):
 header('08    /    COMPACTNESS','질량과 반지름의 비율' if t<158.2 else '두 천체가 만나는 값')
 s=p(151.35,154.9);q=p(158.2,162.9)
 if t<164.3:
  for i in range(2):halo(289+i*465,717,133,t,i)
  math(389,'M / R',70,light,a=1-s)
  htext(391,'콤팩트니스',52,G,a=p(155,157.7))
  math(1169,'C  =',76,Y,209,s)
  a=p(153.15,154.7)
  b=1-p(158.35,159.12)
  d=p(159.12,160.26)
  frac(ler(524,723,p(151.35,153.15)),1169,'M','R',139,75,light,b)
  frac(432,1169,'2G','c²',151,75,G,a*b)
  math(1169,'×',61,M,585,a*b)
  frac(426,1169,'2GM','c² R',219,69,light,d)
  math(1169,'=',61,M,621,p(160.32,160.93))
  frac(775,1169,'Rₛ','R',157,75,G,p(160.6,162.45))
  htext(1411,'단위가 없는 비율' if t<158.2 else '슈바르츠실트 반지름 ÷ 현재 반지름',39,M,a=p(155.6,157.5))
 else:
  math(409,'C  =  Rₛ / R',71,G)
  for i,(name,col,dist0) in enumerate([('지구',Y,6371e3/.00887),('태양',G,696340/2.95)]):
   x=282+482*i;y=821
   # Separate scale for each body; the target radius is fixed on each local zoom.
   q=p(164.3,170.15);b=p(170.15,176.5)
   ratio=dist0**(1-q)*4**q if t<170.15 else 4-3*b
   r=184-26*q-65*b
   limit=r/ratio
   htext(568,name,43,col,x)
   if b<1:sphere(x,y,r,t,i)
   else:sphere(x,y,r,t,2)
   circle((x,y),max(1,limit),G,5)
   if limit>=2:circle((x,y),limit,G,4.5)
   math(1117,['8.9 mm','2.95 km'][i],48,col,x)
   htext(1192,'지평선 반지름',30,M,x)
   v=1/ratio
   txt(x,1317,'1' if b==1 else (f'{v:.3f}' if v>=.001 else f'{v:.1e}'),65 if b==1 else 46,col,1)
   ln((x-165,1397),(x+165,1397),D,12)
   ln((x-165,1397),(x-165+330*v,1397),col,12)
  htext(1481,'각 천체의 축척은 다릅니다',33,M)


def frame(t):
 clock.set_value(t);space(t)
 for end,shot in timeline:
  if t<end:
   shot(t);break
 ln((85,1543),(959,1543),D,2)
 for a,b,s in subs:
  if a<=t*1000<b:
   rows=s.splitlines()
   for j,line in enumerate(rows):htext(1662+(j-(len(rows)-1)/2)*68,line,48,W,498)
   break
 c.get_target().flush()
timeline=[(23.1,launch),(66.5,energy),(83.6,shrink),(99,substitute),(121.25,horizon),(134.1,earth_size),(147.85,sun),(179.5,compact)]
def check(times):
 im=Image.new('RGB',(1080,480*ceil(len(times)/4)))
 for j,t in enumerate(times):
  frame(t)
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((270,480)),(j%4*270,j//4*480))
 im.save(work/'preview.jpg',quality=96)
class RadiusShort:
 def render(self):
  silent=work/'silent.mp4'
  with av.open(str(silent),'w') as dst:
   st=dst.add_stream('h264_nvenc',rate=30)
   st.width=1080;st.height=1920;st.pix_fmt='yuv420p'
   st.options={'preset':'p5','rc':'vbr','cq':'15','b':'0','bf':'0'}
   st.codec_context.max_b_frames=0
   conv=av.video.reformatter.VideoReformatter()
   for index in range(frames):
    frame((index+.5)/30)
    pic=conv.reformat(av.VideoFrame.from_numpy_buffer(buf,format='bgra'),format='yuv420p')
    pic.pts=index
    for packet in st.encode(pic):dst.mux(packet)
    if index%900==0:print(index,flush=True)
   for packet in st.encode():dst.mux(packet)
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(src),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(root/'exports/blackhole01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([1,11,22,32,43,53,59,72,86,93,110,119,126,132,146,157,163,166,173,178])
 else:RadiusShort().render()
