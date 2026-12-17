import os,re,sys,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera, ValueTracker
from pathlib import Path
W='eef6ff';G='ffca65';X='4be1d0';Y='ff829c';Z='8dacf9';M='a1b4cc';D='344a65';B='091322'
cam=Camera(pixel_width=1080,pixel_height=1920)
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




here=Path(__file__).resolve().parent
root=here.parents[2]
out=root/'exports'
out.mkdir(exist_ok=True)
audio=Path(os.getenv('BLOCH_AUDIO',Path.home()/'Downloads/블로흐_구_쇼츠.mp3'))
def seconds(s):
 h,m,s,ms=map(int,re.split('[:,]',s));return 3600*h+60*m+s+ms/1000
rows=[]
for block in (here/'captions.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
 idx,times,s=block.splitlines()
 rows.append([int(idx),*map(seconds,times.split(' --> ')),s])
# Internal caption changes use pauses in the supplied recording.
cuts={1:[(2.48,'불리는')],2:[(8.29,'물리량이지만,' )],3:[(15.41,'연결되므로,')],4:[(23,'측정하더라도')],5:[(26.32,'각각')],6:[(32.1,'나타나면'),(34.21,'되고,')],7:[(38.62,'이용하면'),(41,'사이의')],8:[(45.1,'입자들을')],9:[(49.68,'좌표로,'),(52.7,'사용하면')],10:[(59.36,'가지므로,')],11:[(64.4,'수평 방향에서도')],12:[(68.83,'상태는')],13:[(74.1,'100퍼센트이므로')],15:[(80.9,'바꾸면,'),(83.81,'값이')],16:[(90.22,'내리면')],17:[(94.94,'유지하면서')],19:[(103.08,'도달하면'),(105.82,'거리인')],20:[(110.1,'확률과')],21:[(114.2,'1이므로,'),(115.89,'나누면')],22:[(120.33,'계산하면')],23:[(126.62,'있었지만,'),(128.28,'상태에서')],24:[(132.39,'안에서')],25:[(136.6,'회전시키면서'),(139.32,'사이의')],26:[(143.31,'추가될수록'),(145.83,'나가고,')],27:[(151.65,'회전시켜도')],28:[(156.36,'이내라면')],29:[(162.72,'공간에'),(164.51,'적용하자,')]}
caps=[]
for i,a,b,s in rows:
 for end,token in cuts.get(i,[]):
  j=s.index(token)+len(token)
  caps.append((a,end,s[:j]));s=s[j:].strip();a=end
 caps.append((a,b,s))
@cache(None)
def wrap(s):
 width=lambda s:font(48,0).getlength(s)
 if width(s)<845:return [s]
 pairs=[(s[:k],s[k+1:]) for k,v in enumerate(s) if v==' ']
 return min(pairs,key=lambda p:max(map(width,p)))
for a,b,s in caps:
 assert a<b and max(font(48,0).getlength(l) for l in wrap(s))<873,s
assert ' '.join(v[2] for v in caps)==' '.join(v[3] for v in rows)
def at(a,b):return ease((T-a)/(b-a))
def ring(p,r,h,w=3,a=1,start=0,end=tau):
 c.new_path();c.arc(*p,r,start,end);ink(h,a);c.set_line_width(w);c.stroke()
def group(draw,alpha):
 if alpha<=0:return
 if alpha>=1:draw();return
 c.push_group();draw();c.pop_group_to_source();c.paint_with_alpha(alpha)
O=np.array([525.,784.]);R=323
def direction(t):return np.array([cos(t),-sin(t)])
# Drawing primitives adapted from longforms/bloch_ball/movie.py.
def spin():
 v=at(4.7,6.4)-at(10.7,12.65)
 # A marked rotating body is the classical comparison only.
 txt(525,361,'고유 각운동량' if T<4.7 else '물체의 회전',52,W,a=1-at(10.6,12))
 for k in range(3):ring(O,104+46*k+24*sin(T*2-k),Z,3,(1-v)*.32)
 dot(O,86+140*v,Z,.12)
 ring(O,86+140*v,Z,5)
 txt(*O,'e⁻',73,W,1,1-v)
 if v:
  for j in range(8):
   q=T*1.5+j*pi/4
   path([O+226*v*np.array([cos(q)*cos(u),sin(u)+.21*sin(q)*cos(u)])*.96 for u in np.linspace(-pi/2,pi/2,60)],Z,3,v*(.75+.25*sin(q)))
  for j in range(3):
   c.save();c.translate(*O);c.scale(1,.218);ring((0,740*(j-1)),sqrt(226**2-161**2*(j-1)**2)*v,X,9,v);c.restore()
  point(O+v*np.array([226*cos(1.5*T),46*sin(1.5*T)]),G)
  for j in [-1,1]:ln(O+[-190,-190*j],mix(O+[-190,-190*j],O+[190,190*j],at(8.9,9.6)),Y,12,at(8.9,9.6)*v)
 txt(525,1220,'s = ½' if T<4.7 or T>11.5 else '고전적 모형',66,G,1 if T<4.7 or T>11.5 else 0,(at(1.6,3)-at(4.4,5))+v+at(11.4,12.4))
def analyzer():
 angle=pi/2-.68*at(15.4,18.4)+1.13*at(19,21.2)-1.94*at(21.5,24.7)+1.49*at(24.7,26.2)
 n=direction(angle);d=direction(angle-pi/2)
 txt(525,240,'자기장의 방향',42,M)
 txt(525,342,f'{round(degrees(angle))}°',66,G,1)
 for j in range(-5,6):
  base=O+d*j*39
  for k in range(5):
   u=((T*.48+k/5)%1)
   q=base+n*(u-.5)*508
   ln(q,q+n*19,Z,4,.62*sin(pi*u))
 ring(O,279,D,3)
 arrow(O-n*270,O+n*270,G,5)
 dot(O,54,B);ring(O,54,Z,4);txt(*O,'e⁻',45,W,1)
 for j,h in [(1,X),(-1,Y)]:
  p=O+n*j*335
  dot(p,51,h,.14);ring(p,51,h,4)
  txt(*p,'+' if j==1 else '−',53,h,1)
  if T>18.85:
   for k in range(4):
    t=(T-18.85)*1.8-k
    if t>=0:
     u=t%4/4
     if j==[1,-1,-1,1][int(t//4+k)%4]:dot(mix(O,p,.18+.82*u),10,h,sin(pi*u))
  q=(525-j*209,1280)
  ln(p,mix(p,q,at(23,24.5)),h,2,.52,dash=True)
  dot(q,67,B)
  txt(*q,('+' if j==1 else '−')+('ℏ/2' if T<26.4 else '1'),65,h,1,at(22.9,24.7))
 txt(525,1410,'스핀 성분' if T<26.4 else '측정 결과의 표기',37,M,a=at(23,24))
def rail(y,m):
 ln((202,y),(848,y),D,12)
 for j in range(11):
  x=202+j*64.6
  ln((x,y-14),(x,y+14),M,3)
 for j,l in enumerate(['−1','0','+1']):txt(202+j*323,y+60,l,43,M,1)
 ln((525,y),(525+m*323,y),G,10);point((525+m*323,y),G,16)
def probability():
 p=.5+.5*at(34.25,36.65)-at(37.35,39.45)+.8*at(39.6,42.6)
 m=2*p-1
 txt(525,303,'측정 확률',48,W)
 for j,h in [(1,X),(-1,Y)]:
  x=525-j*210
  txt(x,ler(1280,471,at(29.5,30.7)),'+1' if j==1 else '−1',72,h,1)
  txt(x,593,f'{(p if j==1 else 1-p)*100:.0f}%',69,h,1,at(30.6,31.2))
 for j in range(20):
  q=(183+j%10*76,735+j//10*79)
  scale=at(30.65+j*.045,31.05+j*.045)
  dot(q,28*scale,Y);dot(q,28*scale*sqrt(clamp(20*p-j)),X)
 txt(525,996,f'{p:.2f}  −  {1-p:.2f}  =  {m:.2f}',65,W,1,at(30.6,31.8))
 if T>=31.2:rail(1190,m)
 txt(525+m*323,1109,f'{m:.2f}',50,G,1,at(31.2,32))
 txt(525,1370,'평균값',39,M)


def plane():
 # The 80% example becomes z=.6. A separate sample gives x=.8.
 z=.6+.4*at(61.55,63.3);x=.8+.2*at(63.3,65.2)
 v=at(42.8,45.3)
 for j,h in enumerate((Z,X)):
  n=direction((pi/2)*v if not j else 0)
  q=mix((525,1190),O,v)
  if j and T<45.3:continue
  m=x if j else z
  theta=at(45.3,47.15) if j else 1
  arrow(q-n*R*theta,q+n*(R+70)*theta,h,4)
  for k in range(-4,5):
   p=q+n*k*R/4
   d=np.array([-n[1],n[0]])*9
   ln(p-d,p+d,h,3,theta)
  txt(*(q+n*(R+107)),['z','x'][j],48,h,1,theta)
  for k in [-1,1]:
   txt(*(q+n*k*R+([0,39] if j else [-38,0])),str(k).replace('-','−'),34,M,1,theta)
  if T<75.9:
   g=at(47.25,49.6) if not j else at(49.6,52.45)
   point(q+n*m*R*theta,h,11)
   xx=301+438*j
   txt(xx,1290,('x' if j else 'z')+f' = {m:g}',54,h,1,theta)
   txt(xx,1395,f'P(+) = {(1+m)*50:.0f}%',48,h,1,theta)
   if g:ln(q+n*m*R,q+n*m*R+np.array([0,-z*R] if j else [x*R,0])*g,h,6,1,dash=True)
 if T<47.25:
  txt(525,230,'동일한 상태로 준비',42,W)
  for j in range(10):
   q=(228+j*66,310);dot(q,19,Z if j<5 else X);dot(q,8,W)
 elif T<61.35:txt(525,230,'두 방향의 평균값',49,W)
 elif T<75.9:txt(525,230,'두 방향 모두 100% ?',54,G)
 for k in range(-3,4):
  if not k:continue
  for d in [np.array([1,0]),np.array([0,1])]:
   q=O+d*k*R/4
   ln(q-d[::-1]*R,q+d[::-1]*R,D,2,.62*at(54,57))
 corners=[O+R*np.array(k) for k in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
 u=at(56.05,59.5)
 if u:
  path(corners,Z,a=.08*u,fill=True)
  for j in range(4):ln(corners[j],mix(corners[j],corners[j+1],clamp(4*u-j)),M,4,.86-.56*at(135,148))
 if 52.5<T<75.9:
  p=O+R*np.array([x,-z])
  dot(p,16*at(52.5,54),G)
  ring(p,18+34*(1-at(67.3,70.8)),G,3,at(67.3,68))
  txt(752,355,'(1, 1)',52,G,1,at(67.4,69))
  if T>71.55:
   for j in range(2):
    q=(301+438*j,1458);ln((q[0]-139,1458),(q[0]+139,1458),[Z,X][j],6,at(71.55+1.8*j,72.9+1.8*j))
def project(vec,theta,reveal=1):
 n=direction(theta);d=direction(theta+pi/2)
 p=O+R*vec;m=vec@n;q=O+R*m*n
 col=Y if abs(m)>1.00001 else X
 ln(O-n*R*1.14,O+n*R*1.14,M,3,.6)
 ln(O-n*R,O+n*R,G,5,.75)
 for j in [-1,1]:
  a=O+j*R*n;ln(a-d*20,a+d*20,G,7)
 arrow(O,p,G,6)
 if reveal:
  ln(p,mix(p,q,reveal),W,4,.92,dash=True)
  l=min(26,dist(q,p)*.38,dist(O,q)*.4)
  h=-n*l*np.sign(m);v=d*l*np.sign(vec@d)
  path([q+h,q+h+v,q+v],W,3,ease((reveal-.8)/.2))
  ln(O,q,col,10,ease((reveal-.65)/.35))
  if abs(m)>1:ln(O,O+R*n*np.sign(m),X,10)
  if reveal>.99:point(q,col,12)
 point(p,G,13)
 if dist(p,q)<24:ring(q,23,col,5)
 dot(O,7,W)
 return m
def gauge(m,y=1320):
 col=Y if abs(m)>1.00001 else X
 ln((135,y),(915,y),D,10);ln((265,y),(785,y),M,7)
 for k in [-1,0,1]:
  x=525+260*k
  ln((x,y-17),(x,y+17),W,3);txt(x,y+57,str(k).replace('-','−'),40,M,1)
 x=525+260*m
 ln((525,y),(x,y),col,9);point((x,y),col,14)
 txt(x,y-68,f'{m:.3f}'.replace('-','−'),50,col,1)
def corner():
 # Rotate first toward a valid example to demonstrate projection before testing (1,1).
 u=at(76,77.6)-at(90.35,92.65)
 vec=np.array([1-.2*u,-1+.4*u])
 deg=31*at(79.4,82.6)-31*at(84,86.55)+45*at(96.95,102.95)
 if T>=123.75:
  deg=45-45*at(123.75,124.8)+90*at(125,126.55)-45*at(126.95,128.35)
 theta=radians(deg)
 m=project(vec,theta,at(78,79.4)-at(85.9,86.55)+at(87.3,90.25))
 if deg>.2:ring(O,100,G,4,1,-theta,0)
 if T<107.05:
  txt(525,196,'예시   (0.8, 0.6)' if 77.6<=T<90.35 else '가정   (1, 1)' if T>=92.65 else '측정축에 내린 수선',46,M)
  txt(525,279,f'θ = {deg:.1f}°',60,G,1)
  gauge(m)
  if T>102.9:
   
   path([O,O+[R,0],O+[R,-R]],W,4,at(103,104),dash=True)
   txt(525,1457,'√(1² + 1²) = √2',57,Y,1,at(104,105.6))
 elif T<123.75:
  txt(525,223,'m = √2',71,Y,1)
  for j in [0,1]:
   base=O+direction(pi/4)*R*(1 if j else 0)
   end=O+direction(pi/4)*R*(sqrt(2) if j else 1)
   if T>118.8:
    ln(base,mix(base,end,at(118.8+j*.74,119.54+j*.74)),[X,Y][j],14)
  if T>120.4:
   txt(295,539,'≈ 0.414',46,Y,1,at(120.4,121))
   ln((393,539),(800,509),Y,3,at(120.4,121),dash=True)
  u=at(114.2,115.8)
  for j,s in enumerate(['m = P(+) − P(−)','1 = P(+) + P(−)']):
   if u<1:
    y=1240+j*105-105*j*u
    for k,token in enumerate(s.split()):
     xpos=[262,348,476,616,755][k]
     txt(xpos,y,token,59,[G,M,X,W,Y][k],1,(1-u)*(at(112.4,113.6) if j else at(107,108)))
    ln((687,y),(823,y),Y,5,at(113.65,114.35)*(1-u))
  txt(525,1240,'1 + m = 2 P(+)' if T<116 else 'P(+) = (1 + m) / 2' if T<118.8 else 'P(+) = (1 + √2) / 2',62,W,1,u)
  txt(525,1390,'≈ 120.7%',89,Y,1,at(119,120.45))
  ln((300,1458),(750,1458),Y,6,at(121.4,122.3))
 else:
  txt(525,224,'동시에 가능할까?',54,W)
  txt(525,1262,'x = 1       z = 1',63,G,1)
  txt(525,1390,f'{deg:.0f}°     →     {(1+m)*50:.1f}%',64,Y if m>1.00001 else X,1)
  for j in [-1,1]:ln(O+[R-45,-R+j*45],O+[R+45,-R-j*45],Y,9,at(128.25,129.6))
def sweep():
 # Radial boundary of intersection of all strips scanned so far.
 a=pi*(.25*at(134.901,138.4)+.25*at(139.7,141.6)+.25*at(141.6,144.4)+.25*at(144.4,147))
 phi=np.linspace(0,tau,721)
 rays=np.stack([np.cos(phi),-np.sin(phi)],axis=1)
 lim=np.maximum(abs(rays[:,0]),abs(rays[:,1]))
 support=np.where(phi%pi<=a,1,np.abs(rays@direction(a)))
 poly=O+R*rays/np.maximum(lim,support)[:,None]
 path(poly,X,a=.22,fill=True);path(poly,X,5)
 if T<148.101:
  n=direction(a);d=direction(a+pi/2)
  for j in [-1,1]:
   q=O+R*n*j
   ln(q-255*d,q+255*d,Y,4,at(135,136))
   point(q,Y,10)
   if T>135:
    # Exact portion of the square excluded by each current half-plane.
    box=[O+R*np.array(k) for k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    cut=[]
    for p,b in zip(box,box[1:]+box[:1]):
     z=(p-q)@n*j;w=(b-q)@n*j
     if z>0:cut.append(p)
     if (z>0)!=(w>0):cut.append(mix(p,b,z/(z-w)))
    if cut:path(cut,Y,a=.29,fill=True)
  arrow(O-n*R,O+n*R,G,5)
  txt(525,215,'가능한 영역은 어디까지일까?' if T<135 else '−1 ≤ m ≤ 1',49 if T<135 else 70,W,0 if T<135 else 1)
  txt(525,1360,f'θ = {degrees(a):.1f}°',59,G,1,at(135,136))
 else:
  theta=atan2(.6,.8)
  a=theta+2.55*sin((T-148.101)*.97)*(1-at(157,160))
  r=1-.23*at(154.3,155.9)+.23*at(159.9,162.8)
  vec=direction(theta)*r
  m=project(vec,a)
  txt(525,218,'|m| ≤ r ≤ 1' if T<162.8 else 'x² + z² ≤ 1',74,W,1)
  if T<162.8:
   gauge(m)
   txt(525,1462,f'r = {r:.2f}',50,G,1)
  else:
   ring(O,R,X,8,1,-theta-tau*at(162.8,165.4),-theta)
   txt(525,1330,'반지름 1의 원판',55,X,a=at(164.55,165.6))


def frame(t):
 global T
 clock.set_value(t);T=clock.get_value()
 ink(B);c.paint()
 for atime,label in [(0,'전자 스핀'),(12.4,'스핀 측정'),(29.8,'확률과 평균'),(42.8,'두 방향의 측정'),(75.9,'정사영'),(107.05,'평균에서 확률로'),(130.6,'허용되는 영역')]:
  if t>=atime:head=label
 txt(84,99,head,35,X,left=True)
 ln((380,99),(962,99),D,3);ln((380,99),(380+582*t/167.401,99),X,4)
 group(spin,1-at(12,12.75));group(analyzer,at(12,12.75)-at(29.42,30.16))
 group(probability,at(29.42,30.16)-at(42.68,42.96))
 if t>=42.68:
  group(plane,at(42.68,42.96))
  group(corner,at(75.9,76.32)-at(130.25,130.75))
  group(sweep,at(130.25,130.75))
 for a,b,s in caps:
  if a<=t<b:
   lines=wrap(s)
   for j,l in enumerate(lines):txt(500,1650+(j-(len(lines)-1)/2)*72,l,48,W)
   break
 c.get_target().flush()
if __name__=='__main__':
 if '--check' in sys.argv:
  ts=[3,7,20,28,32,45,54,70,81,89,99,106,114,122,138,144,152,166]
  im=Image.new('RGB',(6*225,3*400))
  for j,t in enumerate(ts):
   frame(t);im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((225,400)),(j%6*225,j//6*400))
  im.save(root/'media/bloch01_check.jpg',quality=96)
 else:
  preview='--preview' in sys.argv
  dest=out/('bloch01_preview.mp4' if preview else 'bloch01.mp4')
  args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-i',str(audio)]
  if preview:args+=['-vf','scale=360:640']
  args+=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)]
  pr=subprocess.Popen(args,stdin=-1)
  for n in range(round(rows[-1][2]*30)):
   frame((n+.5)/30);pr.stdin.write(buf.data)
  pr.stdin.close();assert pr.wait()==0





