import os,re,sys,bisect,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera, Circle, Polygon, VMobject,ValueTracker,TAU,linear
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
def box(x,y,w,h,col,a):
 c.rectangle(x-w/2,y-h/2,w,h);ink(col,a);c.fill()
def circle(o,r,h=G,w=4,a=1,start=0,end=tau):
 if r<=0 or a<=0:return
 c.new_path();c.arc(*o,r,start,end);ink(h,a);c.set_line_width(w);c.stroke()

# Portrait Manim Camera. Geometry is evaluated at the frame midpoint.
import av, json, itertools
from bisect import bisect_right
home=Path(__file__).resolve().parent
root=home.parents[1]; ex=root/'exports'; work=root/'media/lens01'
work.mkdir(parents=True,exist_ok=True)
audio=ex/'행렬식_중력렌즈.mp3'
srt=(ex/'행렬식 중력렌즈.srt').read_text(encoding='utf-8-sig')
def seconds(v):
 h,m,s,ms=map(int,re.split('[:,]',v))
 return h*3600+m*60+s+ms/1000
def wrap(s):
 manual={
 4:'먼저 멀리 떨어진 은하와 관측자 사이에|거대한 질량을 가진 천체를|놓아 보겠습니다.',
 5:'천체의 중력에 의해 빛의 진행 경로가|달라지면서, 은하의 모습이 점차|휘어지고 길게 늘어납니다.',
 8:'은하의 한 부분을 선택하고,|변형되기 전과 후의 표면 밝기를|비교해 보겠습니다.',
 9:'은하의 모양은 크게 달라졌지만,|서로 대응하는 지점의 표면 밝기는|그대로 유지됩니다.',
 13:'각 격자에서 관측되는 빛의 양을|1이라고 하면, 전체 빛의 양은|4가 됩니다.',
 15:'한쪽 방향으로는 줄어들고,|다른 방향으로는 길게 늘어나면서,|관측 화면에서 차지하는 넓이가 증가합니다.',
 18:'단위 면적당 밝기는 그대로지만,|전체 영역에서 들어오는 빛을 모두 더하면|처음보다 4배나 많은 빛이 관측됩니다.',
 25:'그리고 이 행렬의 행렬식에|절댓값을 취하면, 넓이가 몇 배로|변했는지 알 수 있습니다.',
 27:'그런데 우리가 알고 싶은 것은|그 반대입니다.',
 29:'따라서 행렬식의 절댓값에|역수를 취하면, 중력렌즈의 국소적인|확대율을 얻을 수 있습니다.',
 30:'행렬식의 절댓값이 1/10이 되면|확대율은 10배.',
 34:'같은 표면 밝기를 가진 영역이|더 넓은 면적을 차지하면서,|망원경에 들어오는 빛의 총량도 증가합니다.',
 35:'이렇게 평행사변형의 넓이를 계산할 때|사용했던 행렬식은, 수십억 광년 떨어진|은하가 우리에게 얼마나 밝게 보일지를|계산하는 데에도 사용됩니다.'}
 if j in manual:
  v=manual[j].split('|')
  assert ' '.join(v)==s ,(j,v)
  return v
 words=s.split()
 for n in range(1,5):
  best=1e9;ans=None
  for cuts in itertools.combinations(range(1,len(words)),n-1):
   lines=[' '.join(words[p:q]) for p,q in zip((0,*cuts),(*cuts,len(words)))]
   widths=[width(l) for l in lines]
   if max(widths)>857:continue
   cost=np.std(widths)+sum(-58 if l.endswith(',') else -25 if l.endswith(('면','서','고','는지','면서')) else 0 for l in lines[:-1])
   if cost<best:best=cost;ans=lines
  if ans:return ans
 raise ValueError(s)
@cache(None)
def width(s):return font(44,0).getlength(s)
cues=[];lines=[[]];stamps=[]
for j,b in enumerate(srt.strip().split('\n\n'),1):
 k,stamp,*words=b.splitlines();assert int(k)==j
 a,end=map(seconds,stamp.split(' --> '));text=' '.join(words)
 cues.append((j,a,end,text));stamps.append(stamp)
 shown=text
 for old,new in [('영에','0에'),('사분의 일','1/4'),('십분의 일','1/10'),('백분의 일','1/100'),('열여섯 칸','16칸'),('네 칸','4칸'),('네 배','4배'),('열 배','10배'),(' 백 배',' 100배'),('양을 일','양을 1'),('양은 사','양은 4'),('넓이를 일','넓이를 1'),('넓이가 일','넓이가 1')]:
  shown=shown.replace(old,new)
 lines.append(wrap(shown))
ts=[0]+[v[1] for v in cues]+[end]
assert len(cues)==35 and all(0<=round((b[1]-a[2])*1000)<=1 for a,b in zip(cues,cues[1:]))
assert max(map(len,lines))<=4
frames=round(end*30)
assert frames==5127
def save_script():
 (home/'timing.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 content=''.join(f'{j}\n{s}\n'+'\n'.join(lines[j])+'\n\n' for j,s in enumerate(stamps,1))
 for dest in (home/'captions.srt',ex/'lens01.srt'):dest.write_text(content,encoding='utf-8-sig')
def step(j,a=0,b=1):return 1. if i>j else 0. if i<j else f(a,b)
def tween(j,a,k,b):
 l=ler(ts[j],ts[j+1],a);r=ler(ts[k],ts[k+1],b)
 return ease((t-l)/(r-l))
def window(j,k):return step(j,0,.23)-step(k,0,.23)
def glow(x):return sin(pi*x)**2
def alpha(fn,v):
 if v<=.0001:return
 if v>=.9999:return fn()
 c.push_group();fn();c.pop_group_to_source();c.paint_with_alpha(v)
def vec(p,q,h,w=10,a=1):
 x,y=q;v=atan2(y-p[1],x-p[0]);d=dist(p,q)
 if d<2:return
 size=min(32,d*.4)
 ln(p,(x-.53*size*cos(v),y-.53*size*sin(v)),h,w,a)
 path([q]+[(x-size*cos(v+j),y-size*sin(v+j)) for j in [-.44,.44]],h,1,a,True)
def num(x,y,s,col=W,n=58,a=1):txt(x,y,str(s),n,col,1,a)
def label(x,y,s,col=W,n=38,a=1):txt(x,y,s,n,col,a=a)
def spot(pt,v=1):
 dot(pt,37,G,.14*v);dot(pt,22,B,v);dot(pt,17,G,v);dot(pt,6,'fff7cf',v)
def halo(p,v,h=G):
 if 0<v<1:circle(p,20+50*v,h,4,1-v)

sys.path.insert(0,str(root/'media/lens_packages'))
import cv2
cv2.setNumThreads(3)
C=500
A='ffbd62'
def clip(x,y,w,h):
 c.save();c.rectangle(x-w/2,y-h/2,w,h);c.clip()
def put(arr,x,y):
 surf=cairo.ImageSurface.create_for_data(arr,cairo.FORMAT_RGB24,arr.shape[1],arr.shape[0])
 c.save();c.set_source_surface(surf,round(x-arr.shape[1]/2),round(y-arr.shape[0]/2));c.paint();c.restore()
def ring(p,r,h,v=1):
 circle(p,r+1,B,6,v);circle(p,r,h,3,v)
def cross(x,y,v=1):
 for s in (-1,1):
  ln((x+s*12,y),(x+s*27,y),G,3,v);ln((x,y+s*12),(x,y+s*27),G,3,v)
 ring((x,y),11,G,v)
def credit():
 label(C,1454,'M74   ·   ESA/Hubble & NASA, R. Chandar   /   cropped',M,25)
def bracket(l,r,y,h,v=1):
 for x,s in [(l,1),(r,-1)]:path([(x+18*s,y-h),(x,y-h),(x,y+h),(x+18*s,y+h)],W,4,v)
def fraction(x,y,a,b,co=W,n=60,wide=100,v=1):
 num(x,y-n*.65,a,co,n,v);ln((x-wide/2,y),(x+wide/2,y),co,4,v)
 num(x,y+n*.65,b,co,n,v)
def roots(s,m=1):
 d=sqrt(s*s+4*m)
 return (s+d)/2,(s-d)/2
def patch():
 # Hubble M74 crop. Separately remap linear-light luminance for the flux meter.
 raw=cv2.imdecode(np.fromfile(root/'longforms/gravitational_lensing/M74.jpg',np.uint8),1)
 h,w=raw.shape[:2];x,y=round(.442*w),round(.646*h)
 r=min(x,y,w-x,h-y)-12
 crop=cv2.resize(raw[y-r:y+r,x-r:x+r],(1100,1100),interpolation=cv2.INTER_AREA)
 v=np.arange(-550,550,dtype=np.float32)/550
 mask=np.clip((1-np.hypot(v[:,None],v))*4.1,0,1)
 rgb=crop.astype(np.float32)/255
 linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
 lum=(linear@np.array([.0722,.7152,.2126],np.float32))*mask
 bg=np.array(list(rgb255(B))[::-1],np.float32)
 rgb=bg+(crop-bg)*mask[:,:,None]
 return cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_BGR2BGRA),lum
def rgb255(h):return [int(h[j:j+2],16) for j in (0,2,4)]
photo,luma=patch()
@cache(12)
def maps(n,r,rad,lens):
 v=(np.arange(n,dtype=np.float32)-n/2)/float(r)
 x,y=np.meshgrid(v,v)
 if lens:
  d=x*x+y*y;d[n//2,n//2]=1
  a=1-1/d;x*=a;y*=a;x[n//2,n//2]=20
 return (x*(550/rad)+550).astype('float32'),(y*(550/rad)+550).astype('float32')
def sky(x,y,n,r,rad,s,lens=True,flux=False):
 a,b=maps(n,r,rad,lens)
 u=a-np.float32(s*(550/rad))
 pixels=cv2.remap(photo,u,b,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(*rgb255(B)[::-1],255))
 put(pixels,x,y)
 if flux:
  weights=cv2.remap(luma,u,b,cv2.INTER_LINEAR)
  return float(weights.sum(dtype=float)/normal(r,rad))
@cache(5)
def normal(r,rad):return luma.sum(dtype=float)*(r*rad/550)**2
def opening():
 # Magnification of the outer image of the galaxy's nucleus, not of the whole photo.
 d=.84**(1-tween(1,.03,2,.94))*.01**tween(1,.03,2,.94)
 rr=(1-d)**(-.25);s=rr-1/rr
 sky(C,745,876,228,.59,s)
 v=step(1,.11,.39)

 for j in range(64):circle((C,745),228,G,2,.54*v,j*tau/64,(j+.42)*tau/64)
 x=C+rr*228
 cross(x,745,v);ln((x,775),(x,1101),G,2,v,dash=True)
 label(x,1136,'선택한 지점',G,33,v)
 label(288,1224,'행렬식의 절댓값',M,35)
 label(727,1224,'국소 확대율',M,35)
 num(288,1339,f'{d:.3f}',X,81)
 num(727,1339,f'× {1/d:.1f}',G,81)
 ln((501,1209),(501,1382),D,3)
 credit()
def rays():
 s=.71-.65*tween(5,.02,6,.85)
 m=step(4,.43,.96)
 # Thin lens at half distance, same transverse scale for the two segments.
 top=(500+2*s*142,367);obs=(500,892)
 ln((500,321),(500,913),M,2,.64,dash=True)
 ln((180,630),(815,630),D,2)
 sky(top[0],top[1],134,60,1,0,False)
 label(193,364,'멀리 있는 은하',M,34)
 for j,r in enumerate(roots(s,m)):
  v=1 if j==0 else step(4,.5,.93)
  p=(500+r*142,630)
  path([top,p,obs],[X,G][j],4,v)
  for off in (0,.5):
   w=(t*.34+off)%1
   pt=mix(top,p,w*2) if w<.5 else mix(p,obs,w*2-1)
   dot(pt,14,W,.17*v);dot(pt,7,W,v)
 for k in range(24):dot((500,630),m*(63-2.5*k),G,.05*m)
 dot((500,630),14*m,'fff5dc',m)
 label(197,630,'렌즈 천체',G,34,m);label(197,895,'관측자',W,34)
 point(obs,W,9)
 ln((100,954),(900,954),D,2)
 label(224,1140,'관측 영상',M,35)
 # Follow the same rays in the small live image.
 n=464;v=(np.arange(n,dtype=np.float32)-n/2)/118
 xx,yy=np.meshgrid(v,v)
 scale=1-m/np.maximum(xx*xx+yy*yy,1.e-6)
 u=(xx*scale-s)*1100+550
 if m>0:u[n//2,n//2]=1.e5
 img=cv2.remap(photo,u.astype('float32'),(yy*scale*1100+550).astype('float32'),cv2.INTER_LINEAR,borderValue=(*rgb255(B)[::-1],255))
 put(img,586,1191)
 label(225,1222,'중력렌즈',G,40,step(6,.05,.65))
 credit()
def compare():
 # Same physical source location in both images. Both sample chips use the same value.
 s=.27-.17*tween(7,.04,9,.76)
 q=.13+.13*sin(2*pi*tween(8,.15,9,.9))
 a=-.62-1.17*tween(8,.44,9,.95)
 u0,v0=q*cos(a),q*sin(a)
 wx=s+.62*u0;wy=.62*v0;d=hypot(wx,wy)
 r=roots(d)[0]
 xy=[(352+202*.62*u0,552+202*.62*v0),(352+202*r*wx/d,1120+202*r*wy/d)]
 sky(352,552,462,202,.62,0,False)
 sky(352,1120,610,202,.62,s)
 value=photo[round(550+v0*550),round(550+u0*550)]
 color=''.join(f'{x:02x}' for x in value[2::-1])
 for j,(x,y) in enumerate(xy):
  cy=[539,1108][j];v=step(8,.06+.37*j,.32+.38*j)
  label(804,cy-145,['렌즈 효과 전','렌즈 효과 후'][j],M,36)
  ln((x+18,y),(738,cy),G,2,v,dash=True)
  cross(x,y,v)
  box(804,cy,124,124,color,v)
  path([(739,cy-65),(869,cy-65),(869,cy+65),(739,cy+65),(739,cy-65)],W,3,v)
  label(804,cy+118,'표면 밝기',G,32,v)
 num(804,824,'=',G,83,step(8,.71,.97))
 ln((119,798),(611,798),D,2)
 credit()


def unit_grid(x,y,dx,dy,pitch,v):
 for m in range(-dx,dx+1):ln((x+pitch*m,y-dy*pitch),(x+pitch*m,y+dy*pitch),M,2,.38*v)
 for m in range(-dy,dy+1):ln((x-dx*pitch,y+pitch*m),(x+dx*pitch,y+pitch*m),M,2,.38*v)
def squares():
 # Tiny uniform source in a locally linear patch. Area is in equal angular cells.
 # Principal gains 2/3 and 6. Corresponding forward Jacobian has eigenvalues 3/2,1/6.
 x=304;y=833;p=71
 v=tween(14,.46,15,.86)
 w=2*(1-v/3);ht=2*(1+5*v)
 top=y-ht*p/2;bot=y+ht*p/2
 start=step(11,.06,.46);grid_on=step(11,.43,.89)
 label(x,1368,'관측 화면',M,35,grid_on)
 if i==11:
  alpha(lambda:sky(x,y,392,184,1,0,False),1-start)
 unit_grid(x,y,3,7,p,grid_on)
 box(x,y,w*p,ht*p,A,start)
 # Draw the angular ruler over the light, keeping identical interiors.
 clip(x,y,w*p,ht*p)
 for n in range(-6,7):
  ln((x-104,y+p*n),(x+104,y+p*n),B,2,.52*grid_on)
 ln((x,top),(x,bot),B,2,.52*grid_on)
 c.restore()
 n0=step(12,.08,.91)
 if i<=14:
  for j in range(4):
   px=x+(j%2-.5)*p;py=y+(j//2-.5)*p
   a=clamp(n0*4-j)*(1-step(14,.01,.38))
   box(px,py,p-5,p-5,W,.31*a*(1-step(13,0,.45)))
   num(px,py,1 if i>=13 else j+1,B,42,a)
  if i>=12:
   label(x,y+135,'넓이  4칸',G,38,n0*(1-step(14,0,.36)))
 if 14<=i<=16:
  a=step(14,.04,.47)*(1-step(16,.03,.65))
  path([(x-p,y-p),(x+p,y-p),(x+p,y+p),(x-p,y+p),(x-p,y-p)],W,3,.93*a,dash=True)
  for sign in [-1,1]:
   vec((x+sign*151,y),(x+sign*(w*p/2+10),y),X,7,a*(1-step(15,.37,.64)))
   vec((x,y+sign*86),(x,y+sign*(ht*p/2+41)),Y,7,step(15,.21,.45)*a)
 # Split the final rectangle into sixteen equivalent one-cell areas.
 cut=step(16,.13,.93)
 if i==15 or i==16:
  # Compare the stretched patch with the original square's projected height.
  a=step(15,.01,.31)-step(16,.15,.48)
  for yy in [top,bot]:ln((x+w*p/2+5,yy),(x+130,yy),Y,3,a)
  ln((x+117,top),(x+117,bot),Y,3,a)
  box(x+117,y,107,59,B,a)
  num(x+117,y,'× '+format(ht/2,'.1f'),Y,39,a)
 if i>=16:
  x1=x-w*p/2
  for j in range(16):
   b=clamp(16*cut-j)
   box(x,top+(j+.5)*p*.75,w*p-3,p*.75-4,A,b)
   ln((x1,top+j*p*.75),(x1+w*p*b,top+j*p*.75),B,3,b)
   num(x,top+(j+.5)*p*.75,'1',B,31,b)
  box(x,1316,315,46,B,step(16,.5,.97))
  label(x,1316,'한 조각 = 한 칸 넓이',G,31,step(16,.5,.97))
 # Right hand photometer & integrator.
 label(748,401,'표면 밝기',M,40,start)
 box(657,511,72,72,A,start);num(794,511,'1.00',W,65,start)
 ln((589,612),(904,612),D,3,grid_on)
 label(748,707,'총광량',M,40,step(13,.03,.44))
 first=step(13,.24,.84)
 second=step(17,.21,.95)
 count=4*first+12*second
 for n in range(16):
  tx=646+(n%4)*68;ty=829+(n//4)*68
  box(tx,ty,61,61,D,.61*step(13,.28,.48))
  amt=clamp(count-n)
  if amt>0:box(tx,ty,61,61*amt,A,1)
  if 0<amt<1:
   frompt=(x+(n%2-.5)*p,y+(n//2-.5)*p) if n<4 else (x,top+(n+.5)*.75*p)
   ln(frompt,(tx,ty),G,2,.74*glow(amt),dash=True)
   dot(mix(frompt,(tx,ty),amt),11,G)
 if 14<=i<=16:
  label(748,1158,'변형 전  4',M,40)
 elif i>=13:
  num(748,1158,round(count),G,82,first)
 if i>=18:
  for n in range(4):
   a=glow(clamp(step(18,.21,.78)*4-n))
   box(748,829+n*68,285,67,W,.48*a)
   box(x,top+(n*4+2)*p*.75,w*p,3*p,W,.37*a)
  v=step(18,.57,.86)
  label(748,1288,'4배',G,66,v)
  num(C,1440,'16 ÷ 4 = 4',W,53,v)
 if i==19:
  a=step(19,.23,.91)
  r=ler(110,36,a)
  path([(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r),(x-r,y-r)],W,5,a)
def pairshape(pt,v1,v2,scale=1,weight=1,arrows=True,progress=1):
 x,y=pt;a,b=v1;d,e=v2
 def pos(m,n):return (x+scale*((m-.5)*a+(n-.5)*d),y-scale*((m-.5)*b+(n-.5)*e))
 p=[pos(0,0),pos(1,0),pos(1,1),pos(0,1)]
 path(p,G,1,.38*weight*progress,True)
 path([p[1],p[2],p[3]],G,4,weight*progress)
 if arrows:
  vec(p[0],p[1],X,9,weight);vec(p[0],p[3],Y,9,weight)
  dot(p[0],8,W,weight)
 else:path([p[3],p[0],p[1]],G,4,weight)
 return p
def jacobian():
 # Rotate the basis by 45 degrees from the principal frame: J = [[5/6,2/3],[2/3,5/6]].
 sh=tween(21,.72,22,.56)
 x=500;y=ler(826,536,sh);p=ler(374,246,sh)
 unit_grid(x,y,4,4,p/4,1)
 label(x,y-p*.5-93,'관측 화면',X,40)
 o=(x-p/2,y+p/2)
 a=step(20,.14,.51);b=step(20,.49,.91)
 v=step(21,.02,.52)
 box(x,y,p,p,G,.38*v)
 path([(x+p/2,y+p/2),(x+p/2,y-p/2),(x-p/2,y-p/2)],G,4,v)
 vec(o,(o[0]+p*a,o[1]),X,10)
 vec(o,(o[0],o[1]-p*b),Y,10)
 dot(o,10,W,step(20,0,.08))
 label(x,y,'넓이  1',W,43,step(21,.34,.86))
 if i==20:
  ln((o[0]+37,o[1]),(o[0]+37,o[1]-37),W,3,b)
  ln((o[0],o[1]-37),(o[0]+37,o[1]-37),W,3,b)
 if i<22:
  for j,col in enumerate((X,Y)):
   if j==0:
    ln((o[0],o[1]+61),(o[0]+p*a,o[1]+61),col,3,a)
    num(x,o[1]+105,1,col,48,a)
   else:
    ln((o[0]-59,o[1]),(o[0]-59,o[1]-p*b),col,3,b)
    num(o[0]-107,y,1,col,48,b)
  num(C,1354,'1 × 1 = 1',G,60,step(21,.25,.93))
  return
 v=step(22,.19,.9)
 # Carry all four vertices to the source plane, then deform the mapped patch.
 dest=1104
 unit_grid(C,dest,4,4,p/4,step(22,.37,.87))
 label(158,dest,'광원 평면',Y,35,step(22,.44,.81))
 vec((500,695),(500,816),M,6,step(22,.25,.63))
 num(582,752,'F',Y,50,step(22,.34,.64)-step(24,0,.14))
 w=tween(22,.68,23,.86)
 diag=1-w/6;off=2*w/3
 pts=pairshape((C,ler(y,dest,v)),(diag,off),(off,diag),p,v)
 if i==23:
  for k,hue in [(1,X),(3,Y)]:
   start=[(623,dest+123),(377,dest-123)][k==3]
   ln(start,pts[k],hue,3,glow(w),dash=True)
   circle(pts[k],18,hue,4,glow(w))
 if i>=24:
  form=step(24,.07,.87)
  def mat():
   box(750,752,403,172,B,1)
   num(606,749,'J =',W,53)
   bracket(665,912,749,82)
   for row in range(2):
    for col in range(2):
     pos=(730+117*col,714+row*70)
     xy=mix(pts[1 if not col else 3],pos,form)
     num(*xy,[['a','b'],['c','d']][row][col],[X,Y][col],53)
  alpha(mat,step(24,.09,.42))
  if i==24:
   label(C,1406,'야코비 행렬',W,49,step(24,.55,.89))
  if i==25:
   num(C,1416,'| det J |  =  | ad − bc |',W,58,step(25,.02,.52))
   for n in range(2):
    w=glow(clamp((f(.39,.99)*2)-n))
    for j in range(2):circle((730+117*j,714+70*(j^n)),28,G,4,w)
def ratio():
 # Two equally scaled areas. Continuous det-preserving deformation from J to 0.5 I.
 reverse=tween(27,.08,27,.91)
 p=277
 x1=268;x2=737;y=681
 turn=step(26,.27,.71)
 stretch=3**(1-turn)
 diag=(stretch+1/stretch)/4;off=(stretch-1/stretch)/4
 for j,xx in enumerate([x1,x2]):
  label(xx,399,['관측 화면','광원 평면'][j],[X,Y][j],43)
  unit_grid(xx,y,2,2,p/4,.8)
 pairshape((x1,y),(1,0),(0,1),p,1,False)
 pairshape((x2,y),(diag,off),(off,diag),p)
 num(x1,953,'1',X,80)
 fraction(x2,950,'1','4',Y,50,83,step(26,.14,.4))
 v=step(26,.56,.9)
 label(x2,1095,'같은 넓이로 재배열',M,32,v*(1-step(27,0,.18)))
 ang=pi*reverse
 vec((502-49*cos(ang),681+49*sin(ang)),(502+49*cos(ang),681-49*sin(ang)),G,7)
 if i<=28:
  outgoing=clamp(1-2*reverse);incoming=clamp(2*reverse-1)
  label(C,1263,'화면에서 광원으로',M,42,outgoing)
  label(C,1263,'광원에서 화면으로',G,42,incoming)
  num(379,1393,'| det J | =',W,57,outgoing)
  fraction(690,1385,'1','4',Y,51,90,outgoing*step(26,.07,.21))
  label(C,1391,'몇 배로 보일까?',G,50,incoming)
 if i>=28:
  # Translate four non-overlapping quarter areas into the observation patch.
  for k0 in range(4):
   a=clamp(4*step(28,.07,.92)-k0)
   dst=(x1+(k0%2-.5)*p/2,y+(k0//2-.5)*p/2)
   pt=mix((x2,y),dst,ease(a))
   box(*pt,p/2-5,p/2-5,Y,.85*clamp(a*5))
   num(*pt,k0+1,B,50,a)
 if i>=29:
  z=step(29,.04,.65)
  label(C,1146,'국소 확대율',G,44,clamp(3*z-2))
  # Exchange numerator and denominator on separate curved paths.
  num(248,1322,'| μ | =',W,61,clamp(3*z-2))
  for k0,term in enumerate(['1','| det J |']):
   yy=1322+(2*k0-1)*64*(2*z-1)
   num(499+(k0*2-1)*105*sin(pi*z),yy,term,[W,Y][k0],53)
  ln((389,1322),(609,1322),M,3,1-.97*glow(z))
  num(716,1322,'=',W,64,clamp(3*z-2));num(837,1322,'4',G,89,clamp(3*z-2))


def multiples():
 n=10 if i==30 else 100
 # A unit observation area is tiled by 10 or 100 copies of the area of the mapped patch.
 x=500;y=777;p=586
 label(269,367,'행렬식의 절댓값',M,38)
 label(745,367,'국소 확대율',M,38)
 fill=step(i,.05,.68)
 size=p/10
 for j in range(10):
  for k0 in range(10):
   seq=j if n==10 else j*10+k0
   a=clamp(fill*n-seq)
   xx=x+(j-4.5)*size;yy=y+(k0-4.5)*size
   box(xx,yy,size-3,size-(3 if n==100 else 0),D,1)
   box(xx,yy,size-3,size-(3 if n==100 else 0),Y if not seq else A,a)
 for xx,term in [(269,'1 / '+str(n)),(745,'× '+str(n))]:
  num(xx,441,term,Y if xx<500 else G,63,1 if xx<500 else step(i,.48,.86))
 label(C,1163,'넓이 1을 채우는 조각 수',M,37)
 num(C,1289,round(fill*n),G,95)
 num(C,1417,'| μ | = 1 / | det J |',W,52)
def finish():
 # Flux is integrated from the rendered angular samples, with a fixed unlensed reference.
 s=.81-.45*tween(32,.44,33,.89)-.36*tween(33,.89,34,.92)+.31*glow(step(35,0,.94))
 gain=sky(C,755,866,199,.57,s,True,True)
 v=step(33,.16,.91)
 for j in range(64):
  circle((C,755),199,B,7,v*.62,j*tau/64,(j+.5)*tau/64)
  circle((C,755),199,G,3,v,j*tau/64,(j+.5)*tau/64)
 label(C,380,'점질량 렌즈 모형',M,34)
 if i==32:
  num(C,1257,'I(θ) = B(F(θ))',W,53)
  label(C,1356,'화소마다 빛의 출발점 찾기',M,36)
 else:
  label(C,1117,'행렬식이 0인 원',G,36,v)
  if i>=35:
   amp=step(35,.24,.59)
   label(500,626,'국소 확대율',W,32,amp)
   box(500,745,242,165,B,.94*amp)
   fraction(C,745,'1','| det J |',G,41,152,amp)
  for k0,(name,g,col) in enumerate([('렌즈 효과 전',1,M),('전체 관측량',gain,G)]):
   y=1222+111*k0
   label(223,y,name,col,35)
   box(366+g*29,y,58*g,31,col,1)
   num(844,y,f'× {g:.2f}',col,46)
 credit()

sections=[(1,opening),(4,rays),(7,compare),(11,squares),(20,jacobian),(26,ratio),(30,multiples),(32,finish)]
titles=[(1,'행렬식이 0에 가까워지면'),(3,'은하는 왜 더 밝게 보일까?'),(4,'중력이 휘어 놓은 빛의 경로'),(7,'같은 지점의 밝기를 재면'),(10,'밝기는 그대로인데?'),(11,'빛을 한 칸씩 세어 보면'),(14,'넓이가 달라지면'),(18,'같은 밝기, 네 배의 빛'),(19,'넓이의 변화를 계산하려면'),(20,'관측 화면의 작은 정사각형'),(22,'빛이 출발한 곳으로'),(24,'두 화살표가 만드는 행렬'),(26,'행렬식은 넓이의 비율'),(27,'반대로 따라가면'),(29,'확대율은 왜 역수일까?'),(32,'은하 사진에 적용하면'),(34,'넓어진 만큼 더 많은 빛')]
def frame(sec):
 global i,u,t
 clock.set_value(sec);t=clock.get_value();i=bisect_right(ts,t)-1
 u=(t-ts[i])/(ts[i+1]-ts[i])
 ink(B);c.paint()
 j=bisect_right([n for n,fn in sections],i)-1
 n,fn=sections[j]
 v=ease((sec-ts[n])/.48) if j else 1
 if v<1:
  oldi,oldu=i,u;i=n-1;u=1.
  alpha(sections[j-1][1],1-v);i,u=oldi,oldu
 alpha(fn,v)
 j=bisect_right([k for k,s in titles],i)-1
 a=ease((sec-ts[titles[j][0]])/.44) if j else 1.
 label(C,108,'중력렌즈의 수학',G,40)
 for k,v in ((j-1,1-a),(j,a)):
  s=titles[k][1];label(C,203,s,W,min(65,int(865*60/font(60,0).getlength(s))),v)
 ln((80,273),(931,273),D,2);ln((80,273),(80+851*sec/end,273),G,3)
 ln((73,1492),(932,1492),D,2)
 for j,l in enumerate(lines[i]):
  label(502,1614+(j-(len(lines[i])-1)/2)*57,l,W,44)
 c.get_target().flush()

def check(choices):
 im=Image.new('RGB',(4*306,544*ceil(len(choices)/4)))
 for idx,no in enumerate(choices):
  j=int(no);frame(ler(ts[j],ts[j+1],no-j or .8))
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((306,544)),(306*(idx%4),544*(idx//4)))
 im.save(work/'preview.jpg',quality=95)



class LensFluxShort:
 def render(self):
  save_script()
  silent=work/'silent.mp4'
  with av.open(str(silent),'w') as dst:
   st=dst.add_stream('h264_nvenc',rate=30)
   st.width=1080;st.height=1920;st.pix_fmt='yuv420p'
   st.options={'preset':'p5','rc':'vbr','cq':'15','b':'0','bf':'0'}
   st.codec_context.max_b_frames=0
   conv=av.video.reformatter.VideoReformatter()
   for index in range(frames):
    frame((index+.5)/30)
    rgb_frame=av.VideoFrame.from_numpy_buffer(buf,format='bgra')
    output=conv.reformat(rgb_frame,format='yuv420p');output.pts=index
    for packet in st.encode(output):dst.mux(packet)
    if index%900==0:print(index,flush=True)
   for packet in st.encode():dst.mux(packet)
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(audio),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',str(ex/'lens01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([2,5,9,13,15,17,18,23,24,26,28,29,30,31,33,35])
 else:LensFluxShort().render()
