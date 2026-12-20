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
root=home.parents[1]; ex=root/'exports'; work=root/'media/inverse02'
work.mkdir(parents=True,exist_ok=True)
audio=ex/'역문제.mp3'
srt=(ex/'역문제.srt').read_text(encoding='utf-8-sig')
def seconds(v):
 h,m,s,ms=map(int,re.split('[:,]',v))
 return h*3600+m*60+s+ms/1000
def wrap(s):
 manual={
 2:'이 두 정보를 이용하면,|오른쪽에 어떤 사진이 찍힐지|계산할 수 있습니다.',
 6:'반대로 관측 결과로부터|그 결과를 만들어 낸 조건을|추정하는 문제를 역문제라고 합니다.',
 10:'사진 속에 길게 휘어진 빛의 띠에서|점을 하나 선택합니다.',
 18:'물체는 1초 동안 5m,|2초 동안 20m를 낙하했습니다.',
 20:'1초가 지날 때마다 속력이|초속 10m씩 증가할 때, 곡선이|두 관측점을 모두 통과합니다.',
 24:'그런데 세 점을 고정한 채,|그 사이의 곡선을 얼마든지|다르게 그릴 수 있습니다.',
 35:'이 움직임은 수평 용수철에 연결된|물체의 진동일 수도 있고, 원을 따라|일정한 속력으로 회전하는 물체를|옆에서 관찰한 모습일 수도 있습니다.',
 38:'역문제를 풀기 위해서는|무엇을 모르는지와 함께, 어떤 관측이|서로 다른 원인을 구별해 줄 수|있는지도 판단해야 합니다.'}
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
 for old,new in [('일 초','1초'),(' 이 초 ',' 2초 '),('삼 초','3초'),('사 초','4초'),('사십오 미터','45m'),('오 미터','5m'),('이십 미터','20m'),('초속 십 미터','초속 10m'),('팔십 미터','80m'),('구십이 미터','92m')]:
  shown=shown.replace(old,new)
 lines.append(wrap(shown))
ts=[0]+[v[1] for v in cues]+[end]
assert len(cues)==38 and all(0<=round((b[1]-a[2])*1000)<=1 for a,b in zip(cues,cues[1:]))
assert max(map(len,lines))<=4
frames=round(end*30)
assert frames==5330
def save_script():
 (home/'timing.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 content=''.join(f'{j}\n{s}\n'+'\n'.join(lines[j])+'\n\n' for j,s in enumerate(stamps,1))
 for dest in (home/'captions.srt',ex/'inverse02.srt'):dest.write_text(content,encoding='utf-8-sig')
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
def fraction(x,y,a,b,co=W,n=60,wide=100,v=1):
 num(x,y-n*.65,a,co,n,v);ln((x-wide/2,y),(x+wide/2,y),co,4,v)
 num(x,y+n*.65,b,co,n,v)
def patch():
 # Hubble M74 crop with radial edge feathering.
 raw=cv2.imdecode(np.fromfile(root/'longforms/gravitational_lensing/M74.jpg',np.uint8),1)
 h,w=raw.shape[:2];x,y=round(.442*w),round(.646*h)
 r=min(x,y,w-x,h-y)-12
 crop=cv2.resize(raw[y-r:y+r,x-r:x+r],(1100,1100),interpolation=cv2.INTER_AREA)
 v=np.arange(-550,550,dtype=np.float32)/550
 mask=np.clip((1-np.hypot(v[:,None],v))*4.1,0,1)
 bg=np.array(list(rgb255(B))[::-1],np.float32)
 rgb=bg+(crop-bg)*mask[:,:,None]
 return cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_BGR2BGRA)
def rgb255(h):return [int(h[j:j+2],16) for j in (0,2,4)]
photo=patch()
R='ff8492';P='b59bff';S='101e32'
def blend(h,q,v):
 return ''.join('%02x'%round(ler(a,b,v)) for a,b in zip(rgb255(h),rgb255(q)))
def draw_arr(img,x,y,span,opacity=1):
 c.save();c.translate(x,y);c.scale(span/img.shape[1],span/img.shape[0])
 surf=cairo.ImageSurface.create_for_data(img,cairo.FORMAT_RGB24,img.shape[1],img.shape[0])
 c.set_source_surface(surf,-img.shape[1]/2,-img.shape[0]/2);c.paint_with_alpha(opacity);c.restore()
def rune(x,y,a0,hue=G):
 circle((x,y),40,hue,3,a0*.4)
 num(x,y,'?',hue,64,a0)
def back(p,q,h,v,a=1):
 m=mix(p,q,v)
 ln(p,q,h,3,.48*a,dash=True)
 dot(m,17,h,.24*a);dot(m,8,h,a)
def fliparrow(x,y,v,a=1):
 angle=v*pi
 dx,dy=27*cos(angle),-27*sin(angle)
 vec((x-dx,y-dy),(x+dx,y+dy),blend(M,G,v),5,a)
def gridbox(x,y,w,h,n,vis):
 clip(x,y,w,h)
 for a in range(-n,n+1):
  xx=x+w*a/n;yy=y+h*a/n
  ln((xx,y-h/2),(xx,y+h/2),D,1.7,vis)
  ln((x-w/2,yy),(x+w/2,yy),D,1.7,vis)
 c.restore()
# Synthetic point-mass observation and physical reconstruction from the outer image.
radius=.40;offset=.46;ang=-.53
def obs(n,scale,mass):
 s=np.arange(n,dtype='float32')-n*.5
 x,y=np.meshgrid(s/scale,s/scale)
 r2=x*x+y*y;r2[n//2,n//2]=1
 mult=1-np.float32(mass)/r2
 a=(x*mult-offset*cos(ang))*550/radius+550
 b=(y*mult-offset*sin(ang))*550/radius+550
 if mass:a[n//2,n//2]=-1000
 return cv2.remap(photo,a.astype('float32'),b.astype('float32'),cv2.INTER_LINEAR,borderValue=(*rgb255(B)[::-1],255))
def lenspoint(x,y):
 wx=offset*cos(ang)+x*radius;wy=offset*sin(ang)+y*radius
 d=np.hypot(wx,wy)
 ratio=(1+np.sqrt(1+4/(d*d)))/2
 return wx*ratio,wy*ratio
observation=obs(1512,475,1)
def recover(n):
 v=(np.arange(n,dtype='float32')-n/2)/(n/2)
 x,y=np.meshgrid(v,v);a,b=lenspoint(x,y)
 return cv2.remap(observation,(756+a*475).astype('float32'),(756+b*475).astype('float32'),cv2.INTER_LINEAR,borderValue=(*rgb255(B)[::-1],255))
restored=recover(512)
def lenslaw(x,y,size,v):
 num(x-size*.49,y,'β = θ −',W,round(size*.48),v)
 fraction(x+size*.67,y,'θ','|θ|²',X,round(size*.40),size*.78,v)
def lens_strip():
 hide=step(3,.13,.74)-step(5,.02,.32)+step(6,.26,.56)-step(7,.07,.28)+step(8,.13,.84)-step(14,.17,.73)
 result=step(2,.21,.9)-step(5,.03,.23)+step(5,.62,.9)
 draw_arr(photo if i<14 else restored,178,320,196,1-hide)
 rune(178,320,hide)
 lenslaw(501,320,92,step(1,.22,.74))
 draw_arr(observation,824,320,221,result)
 rune(824,320,1-result)
 for k0,x in enumerate([178,501,824]):
  hi=glow(step(7,.05+.25*k0,.48+.25*k0))
  ln((x-101,444),(x+101,444),G,5,hi)
def strip(stage):
 for x,name in zip([178,501,824],['입력','법칙','결과']):
  label(x,169,name,M,37)
  ln((x-102,444),(x+102,444),D,2)
 direction=(step(4,.06,.88)-step(5,.03,.4)+step(6,.06,.36))
 for x in (338,663):fliparrow(x,320,direction)
 if stage==0:lens_strip()
 elif stage==1:fall_strip()
 else:motion_strip()
def lens():
 strip(0);credit()
 if i<8:
  # Same source seen through increasing lens strength.
  mass=step(2,.04,.85)
  k=tween(1,.02,1,.95)
  d=tween(4,.79,5,.19)
  span=824-165*d
  if i<3:
   # Recenter source before the lens is introduced.
   if i==1:
    gridbox(C,935,860,833,10,.45*k)
    draw_arr(photo,C+offset*cos(ang)*255*k,930+offset*sin(ang)*255*k,ler(572,204,k))
    for r0 in [100,190,270,356]:
     circle((C,930),r0,X,2,.31*k)
    dot((C,930),9,G,k)
   else:
    draw_arr(obs(766,237,mass),C,930,824)
    gridbox(C,935,860,833,10,.45*(1-mass))
    for r0 in [100,190,270,356]:circle((C,930),r0,X,2,.31*(1-mass))
    dot((C,930),9,G,1-mass)
   label(C,1380,'광원과 렌즈' if i==1 else '계산된 관측 영상',M,38)
  else:
   draw_arr(observation,C,ler(931,883,d),span)
   if i<=4:
    label(C,1380,'모의 관측 사진',M,39)
    v=step(4,.04,.9)
    vec((802,1276),(802-594*v,1276),G,6,v)
   else:
    fw=step(5,.03,.88)-step(6,.01,.27)
    inv=step(6,.17,.92)-step(7,.09,.52)
    for k0,frac in enumerate([fw,inv]):
     h=[X,G][k0]
     a,b=[(207,1301),(797,1301)][::1-2*k0]
     vis=step(5+k0,.0,.14)-step(6+k0,.02,.17)
     label(209,1217,'광원',h,40,vis);label(795,1217,'사진',h,40,vis)
     vec(a,mix(a,b,frac),h,7,vis)
     dot(mix(a,b,frac),11,h,vis)
    if i==7:
     label(C,1276,'어느 칸이 비어 있는가?',G,49,step(7,.07,.52))
  return
 # Vertically expanded version of the two images.
 a=step(8,.02,.91)
 center=(C,ler(883,700,a))
 span=ler(659,481,a)
 draw_arr(observation,*center,span)
 label(152,701,'관측',M,39,a)
 label(152,1176,'광원',M,39,a)
 v=step(9,.03,.72)*(1-step(10,.0,.6))
 circle(center,151,X,3,.74*v)
 dot(center,10,G,v)
 num(836,696,'M',G,52,v)
 gridbox(C,1186,414,408,8,.64*a)
 def start(x,y):
  r,b=lenspoint(x,y)
  return C+span*475*r/1512,center[1]+span*475*b/1512
 def endpt(x,y):return C+203*x,1186+203*y
 a0,b0=.26,-.26
 l=start(a0,b0);r=endpt(a0,b0)
 if 10<=i<=13:
  v=1-step(13,0,.15)
  q=1-step(10,.07,.77)
  pos=start(a0-q*.6,b0+q*.58)
  cross(*pos,v)
  halo(pos,step(10,.54,.97))
  if i>=11:
   m=step(11,.05,.87)
   ln(l,mix(l,r,m),G,3,.8*v,dash=True)
   dot(mix(l,r,m),9,G,v)
   cross(*r,step(11,.73,.98)*v)
   if i==12:
    h=''.join('%02x'%n for n in restored[189,322,2::-1])
    dot(mix(l,r,f(.03,.8)),17,h)
    ring(mix(l,r,f(.03,.8)),18,W)
 if i>=13:
  # Scan the source by inverse resampling the observed outer arc.
  t0=step(13,.0,.92)
  clip(C,983+203*t0,406,406*t0)
  draw_arr(restored,C,1186,406);c.restore()
  if i==13:
   for k0 in range(14):
    y=2*t0-1-.015*k0
    x=.93*sqrt(max(.0,1-y*y))*sin(t*5+k0*3.31)
    if x*x+y*y>.92:continue
    p,q=start(x,y),endpt(x,y)
    d=(t*1.14+k0/14)%1
    v=glow(t0)**.4
    dot(p,6,G,v)
    ln(p,q,X,1.6,.29*v,dash=True)
    dot(mix(p,q,d),7,W,v)
   ln((299,983+406*t0),(701,983+406*t0),G,3,glow(t0))
  if i==14:
   label(822,1180,'복원',G,44,f(.1,.55))
   circle((C,1186),206,G,3,.57*glow(f()))


def gravity():
 return 10-6*step(17,.04,.6)+8*step(19,.05,.47)-5*step(19,.49,.96)+3*step(20,.03,.52)
def fall_strip():
 v=step(15,.27,.88)-step(19,.02,.24)
 k=step(22,.2,.93)
 num(178,287,'t',X,70);label(178,378,'시간',M,31)
 num(824,287,'s',Y,70);label(824,378,'낙하 거리',M,31)
 num(411,320,'½',W,53,1-k);num(593,320,'t²',W,53,1-k)
 for x in (442,565):dot((x,321),3,M,1-k)
 num(503,320,f'{gravity():.1f}',G,45,(1-v)*(1-k))
 box(503,320,90,81,G,.09*v)
 num(503,320,'?',G,62,v)
 if i>=22:
  w=step(32,.06,.66)
  rune(501,320,k*(1-w))
  num(501,320,'f (t)',G,65,w)
 ln((501-44-65*k,444),(501+44+65*k,444),G,4,step(15,.22,.74))
def ball(p,h,r=24,v=1):
 x,y=p
 grad=cairo.RadialGradient(x-.36*r,y-.45*r,0,x,y,r)
 for s,co in [(0,blend(h,W,.84)),(.49,h),(1,blend(h,B,.45))]:
  grad.add_color_stop_rgba(s,*rgb(co),v)
 c.new_path();c.arc(x,y,r,0,tau);c.set_source(grad);c.fill()
def delta(x,mode):
 a=x*x*(x-1)*(x-2)
 return a*(x-3)/8 if mode==2 else a*.4*mode
def fall():
 strip(1)
 g=gravity()
 erase=step(22,.14,.91)
 dif=step(24,.02,.34)
 extend=step(25,.02,.58);extend2=step(30,.01,.48)
 new=step(26,.11,.43)
 move=step(17,0,.41)
 tr=step(18,.02,.91)
 xmax=2.19+extend+extend2
 ymax=25+35*extend+40*extend2
 x0=134;dx=(572+103*erase)/xmax
 y0=1146-113*dif;dy=(y0-556)/ymax
 def xy(x,y):return (x0+dx*x,y0-dy*y)
 def fx(x,m):return xy(x,5*x*x+delta(x,m))
 def graph():
  for n in range(1,11):
   v=1-extend if n%2 else 1-extend2 if n%4 else 1
   if n>5:v*=extend
   if not v:continue
   yy=xy(0,5*n)[1]
   if yy<542:continue
   ln((x0,yy),xy(xmax,5*n),D,2,.56*v);num(83,yy,str(5*n),M,33,v)
  for n in range(12,21,4):
   yy=xy(0,5*n)[1]
   if yy>=542:
    ln((x0,yy),xy(xmax,5*n),D,2,.56*extend2);num(83,yy,str(n*5),M,33,extend2)
  for n in range(1,5):
   xx=xy(n,0)[0]
   if xx>x0+xmax*dx:continue
   v=[1,1,extend,extend2][n-1]
   ln((xx,556),(xx,y0),D,2,.75*v)
   num(xx,y0+40,n,M,36,v)
  vec((x0,y0),(x0,514),M,3)
  vec((x0,y0),(x0+xmax*dx+14,y0),M,3)
  num(99,y0+34,0,M,33)
  label(242,503,'거리 (m)',M,32)
  label(x0+xmax*dx-28,y0+81,'시간 (초)',M,31)
  # Predicted interval has no filled gold markers.
  if i>=25:
   L=xy(2+new,0)[0];H=xy(xmax,0)[0]
   vis=extend-new+extend2
   box((L+H)/2,(y0+556)/2,max(H-L,0),y0-556,P,.085*vis)
   label((L+H)/2,505,'예측',P,33,vis)
 alpha(graph,step(15,.14,.72))
 if i<=22:
  hidden=step(17,.12,.62)-step(19,0,.17)
  q=step(16,.02,.65)
  length=2*q
  if length>0:
   path([xy(x,g*x*x/2) for x in np.linspace(0,length,121)],X,7,(1-hidden)*(1-erase))
  a=step(15,.3,.78)*(1-erase)
  # Physical ruler increases downward. The graph measures distance from release.
  repeat=step(20,.56,.69)-step(21,.1,.74)
  p=2*q*(1-move)+2*tr-2*repeat
  yb=586+20*(p/2)**2*25
  ln((850,586),(850,1086),M,3,.68*a)
  for j in range(21):
   yy=586+25*j
   ln((850,yy),(850+(24 if j%5==0 else 11),yy),M,3,a)
   if j%5==0:num(908,yy,j,M,32,a)
  num(850,507,'m',M,37,a)
  for n in range(9,0,-1):
   z=max(0,p-n*.044)
   dot((810,586+125*z*z),18-n,Y,(1-n/10)*.34*a*(glow(q)+glow(tr)+glow(step(21,.1,.74))))
  reset=glow(move)+glow(step(20,.56,.69))
  ball((810,yb),Y,25,a*max(0,1-3*reset))
  if i==21:
   v=glow(f(.02,.91))**.34
   mark=xy(p,5*p*p)
   dot(mark,10,Y,v);ln((810,yb),mark,Y,2,.57*v,dash=True)
   halo(mark,f(.25,.72),Y)
  if 16<=i<=18:
   mark=xy(p,5*p*p)
   ln((810,yb),mark,Y,2,.57*(1-move+step(18,.02,.25)),dash=True)
   dot(mark,10,Y,(1-move+step(18,0,.19))*max(0,1-3*reset))
  fv=step(15,.15,.76)*(1-erase)
  num(385,1324,'s = ½',W,62,fv);num(503,1324,'g',G,68,fv);num(565,1324,'t²',W,62,fv)
  label(501,1416,'중력 가속도',G,34,(step(16,.29,.64)-step(19,.01,.24))*fv)
  slider=step(19,.01,.23)*fv
  if slider>0:
   xg=199+(g-4)*60
   ln((199,1413),(679,1413),D,7,slider)
   for n in range(9):dot((199+n*60,1413),6,M,slider)
   dot((xg,1413),18,G,slider)
   num(821,1413,f'{g:.1f} m/s²',G,42,slider)
 if i>=23:
  K=step(23,.07,.91)
  xx=2*K+step(25,.32,.9)+step(30,.29,.72)
  a1=step(24,.03,.53);a2=step(24,.38,.95)
  v1=1-step(26,.5,.85);v2=1-step(26,.62,.97)
  nxt=step(28,.02,.91)
  candidates=[(0,X,xx,1),(a1,P,xx,a1*v1),(-a2,R,xx,a2*v2),(2,Y,nxt*(3+step(30,.35,.91)),step(28,.02,.2))]
  def curve(mode,h,lim,v):
   if lim<.01 or v<=0:return
   j=2+new
   for lo,hi,dashed in [(0,min(lim,j),False),(j,lim,True)]:
    if hi<=lo:continue
    path([fx(x,mode) for x in np.linspace(lo,hi,131)],h,6,v,False,dashed)
   p=fx(lim,mode)
   if lim>j+.04:
    ring(p,9,h,v)
   elif lim<j-.01:dot(p,9,h,v)
  for m,h,lim,v in candidates:curve(m,h,lim,v)
  if i>=25:
   for m,h,yy,v in [(1,P,52.2,v1),(-1,R,37.8,v2),(0,X,45,1)]:
    x,y=xy(3,yy);vv=step(25,.79,.97)*v*(1-extend2)
    num(x+96,y,f'{yy:g} m',G if m==0 and i>=26 else h,38,vv)
    if m and i==26:
     for s in [-1,1]:ln((x-15,y-15*s),(x+15,y+15*s),h,5,step(26,.3,.5)*v)
  if i>=30:
   for n,h,v in [(80,X,step(30,.68,.79)),(92,Y,step(30,.83,.96))]:
    x,y=xy(4,n)
    num(x+99,y,f'{n} m',h,43,v)
  # Coordinates on the magnified difference graph are measured in metres.
  if dif>0:
   w=step(28,0,.35)
   label(315,1160,'낙하 거리 차이',W,34,dif)
   label(808,1160,'확대',M,30,dif)
   ln((486,1160),(546,1160),X,5,dif)
   label(632,1160,'포물선',X,31,dif)
   base=1327
   limit=2+w
   scale=.32+.25*w
   def dp(x,m):return 151+682*x/limit,base-106*delta(x,m)/scale
   ln((151,base),(833,base),X,4,dif)
   for n in range(4):
    p,q=dp(n,0)
    if p>834:continue
    ln((p,1224),(p,1421),D,2,dif)
    num(p,1445,str(n)+' s',M,31,dif)
   num(88,base,0,M,30,dif)
   for m,h,lim,v in candidates[1:]:
    if v>0 and lim>.01:
     path([dp(x,m) for x in np.linspace(0,min(limit,lim),121)],h,5,v*dif)
   for n in range(4):
    if n<=limit:dot(dp(n,0),9,G,dif)
   for s in [-1,1]:
    num(880,base+s*78,'+' if s==-1 else '−',M,39,dif)
   if i==27:
    z=3*f(.04,.94)
    dot(fx(z,0),10,W)
    num(412,685,'s = 5t²',X,60,glow(f())**.35)
   if i==29:
     k=3*f(.05,.95)
     ln(dp(k,0),dp(k,2),Y,3,.8)
     dot(dp(k,2),9,W)
     dot(fx(k,2),9,W)
   if i>=31:
    a=step(31,.03,.53)-step(32,.06,.45)
    x,y=xy(4,92)
    hi=xy(4,80)[1]
    for yy in (y,hi):ln((x-36,yy),(x-15,yy),G,3,a)
    ln((x-36,y),(x-36,hi),G,3,a)
    num(x-120,(y+hi)/2,'12 m',G,42,a)
  if i==23:
   label(C,1344,'출발점과 두 관측점',G,40,glow(f())**.4)
 for n,vis in enumerate([step(16,0,.16),step(18,.41,.53),step(18,.83,.96),new]):
  if vis<=0:continue
  q=xy(n,5*n*n)
  spot(q,vis)
  if 18<=i<=21 and n:
   label(q[0]-101,q[1]-46,f'{5*n*n} m',G,34,vis)
   halo(q,step(20,.36+.11*n,.64+.12*n))
   if i==19 or i==20:
    pred=xy(n,g*n*n/2)
    ln(pred,q,R,4,step(19,.0,.12)*(1-step(20,.28,.52)),dash=True)
    ring(pred,9,X,step(19,.0,.12)*(1-step(20,.28,.52)))
  if i==29:
   halo(q,step(29,.03+n*.19,.38+n*.19))
  if n==3:halo(q,step(26,.28,.58))


def phase(sec):return tau*(sec-ts[33])/3.28+.22
def motion_strip():
 rune(178,320,1);rune(501,320,1)
 ln((728,318),(920,318),M,3,.8)
 dot((824+95*cos(phase(t)),318),13,G)
 label(824,385,'좌우 위치',M,30)
 for x in (178,501):ln((x-102,444),(x+102,444),G,4)
def motion():
 strip(2)
 k=phase(t)
 spring=step(35,.01,.32)
 orbit=step(35,.36,.56)
 side=step(35,.57,.94)
 top=step(37,.015,.57)
 a=(.35*spring+.46*orbit)*(1-side)+top*pi/2
 # Orthographic projection of (x,y,z), rotating the camera about x.
 cx=515
 y1=ler(906,739,spring)
 y2=1201
 r=207
 def proj(mid,x,y=0,z=0):return (cx+x,mid+y*sin(a)-z*cos(a))
 def loc(mid,p,rot):return proj(mid,r*cos(p),r*sin(p)*rot)
 p1=loc(y1,k,0);p2=loc(y2,k,1)
 both=step(35,.81,.99)-step(37,0,.24)
 if i>=35:
  for mid,v in [(y1,spring),(y2,orbit)]:
   for n in range(-4,5):
    d=n*52
    ln(proj(mid,d,-208),proj(mid,d,208),D,1.8,.5*sin(a)*v)
    ln(proj(mid,-260,d),proj(mid,260,d),D,1.8,.5*sin(a)*v)
   ln(proj(mid,-259),proj(mid,259),M,2,.55*v)
  label(190,544,'용수철 진동',X,36,spring)
  label(186,1000,'등속 원운동',Y,36,orbit)
  label(834,544,'옆에서',G,36,both)
  label(834,544,'위에서',G,36,top)
  label(844,742,'직선',X,40,step(37,.46,.7))
  label(844,1202,'원',Y,40,step(37,.68,.91))
 # anchored helix deforms with length and viewing direction
 if spring>0:
  anchor=-380
  length=p1[0]-cx-anchor-35
  wall=[proj(y1,anchor,yy,zz) for yy,zz in [(-43,-45),(43,-45),(43,45),(-43,45)]]
  path(wall,D,3,spring,True)
  ln(proj(y1,anchor,0,-54),proj(y1,anchor,0,54),M,7,spring)
  ln(proj(y1,anchor,-51),proj(y1,anchor,51),M,7,spring)
  helix=[proj(y1,anchor+15+length*z,25*sin(26*pi*z),25*cos(26*pi*z)) for z in np.linspace(0,1,338)]
  path([proj(y1,anchor),*helix,p1],X,4,.84*spring)
 ln((cx-r,y1),(cx+r,y1),blend(G,X,spring),5,.63)
 for side0 in [-1,1]:
  ring((cx+side0*r,y1),7,blend(G,X,spring))
 if orbit>0:
  trace=[loc(y2,v,1) for v in np.linspace(0,tau,193)]
  path(trace,Y,5,.73*orbit)
  ln((cx,y2),p2,Y,4,orbit*(1-both))
  dot((cx,y2),8,M,orbit*(1-both))
  if i==37 or i==38:
   p=k+1.13
   vec(loc(y2,p-.17,1),loc(y2,p,1),Y,7,top)
 if both>0:
  ln(p1,p2,G,3,both,False,True)
  for y in [y1,y2]:
   ln((cx-r,y),(cx+r,y),G,4,both)
  label(848,960,'가로 위치',G,32,both)
  label(848,1005,'일치',G,32,both)
  for s in (-1,1):
   ln((cx+s*r,y1+12),(cx+s*r,y2-12),D,2,.55*both,False,True)
 for mid,rot,col,vis in [(y1,0,blend(G,X,spring),1),(y2,1,Y,orbit)]:
  if not vis:continue
  for n in range(16,0,-1):
   dot(loc(mid,k-n*.045,rot),19-n*.85,col,.27*vis*(1-n/17))
  p=loc(mid,k,rot)
  dot(p,42,col,.11*vis)
  ball(p,blend(col,G,both),27,vis)
 if i==38:
  v=step(38,.31,.8)
  # Preserve both full orbits, show the collapsing x coordinate again in the header.
  for y,rot,col in [(y1,0,X),(y2,1,Y)]:
   q=loc(y,k,rot)
   ln(q,(q[0],y),G,3,v,dash=True)
   ring((q[0],y),12,G,v)
 if i==34:
  label(500,1092,'가로 위치만 기록',M,37,glow(f())**.3)

titles={1:'사진은 어떻게 만들어질까?',3:'사진에서 원래 은하로',5:'순문제   ·   결과 계산',6:'역문제   ·   원인 추정',7:'어떤 정보가 주어졌을까?',8:'입력 복원',15:'숫자 하나를 모른다면?',20:'매개변수 추정',22:'식 전체를 모른다면?',25:'세 곡선의 예측',26:'관측점을 하나 더 추가하면?',28:'네 점을 지나는 또 다른 곡선',30:'같은 관측값, 다른 예측',32:'함수 추정',33:'결과만 주어진다면?',35:'서로 다른 두 모형',36:'옆에서는 같은 움직임',37:'관측 방향을 바꾸면?',38:'두 모형을 구별하는 관측'}
def frame(sec):
 global t,i,u
 clock.set_value(sec);t=clock.get_value();i=min(38,bisect_right(ts,t)-1);u=(t-ts[i])/(ts[i+1]-ts[i])
 ink(B);c.paint()
 j=max(n for n in titles if n<=i)
 v=ease((t-ts[j])/.42) if j>1 else 1
 if v<1:label(C,82-16*v,titles[max(n for n in titles if n<j)],W,52,1-v)
 label(C,82+16*(1-v),titles[j],W,52,v)
 draw=lens if i<15 else fall if i<33 else motion
 if i in [15,33] and t-ts[i]<.52:
  old,u0=i,u
  v=ease((t-ts[i])/.52)
  i-=1;u=1
  alpha(lens if old==15 else fall,1-v)
  i=old;u=u0
  alpha(draw,v)
 else:draw()
 ln((73,1492),(932,1492),D,2)
 for k,l in enumerate(lines[i]):label(502,1614+(k-(len(lines[i])-1)/2)*57,l,W,44)
 c.get_target().flush()

def check(choices):
 im=Image.new('RGB',(4*306,544*ceil(len(choices)/4)))
 for idx,no in enumerate(choices):
  j=int(no);frame(ler(ts[j],ts[j+1],no-j or .8))
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((306,544)),(306*(idx%4),544*(idx//4)))
 im.save(work/'preview.jpg',quality=95)



class InverseShort:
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
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',str(ex/'inverse02.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([1,3,6,11,13.6,14,16,18.97,19.42,21,24.96,25.97,26.6,28.95,30.98,32,34,35.61,36,37.98])
 else:InverseShort().render()
