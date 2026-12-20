import os,re,sys,bisect,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera, Circle, Polygon, VMobject,ValueTracker,TAU,linear
from pathlib import Path
W='eef6ff';G='ffda53';X='54abff';Y='ff6372';Z='8dacf9';M='a1b4cc';D='344a65';B='091322'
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
root=home.parents[1]; ex=root/'exports'; work=root/'media/jacobian01'
work.mkdir(parents=True,exist_ok=True)
audio=ex/'공간무한확대.mp3'
srt=(ex/'공간무한확대.srt').read_text(encoding='utf-8-sig')
def seconds(v):
 h,m,s,ms=map(int,re.split('[:,]',v))
 return h*3600+m*60+s+ms/1000
def wrap(s):
 manual={
  3:'기준점에서 오른쪽으로 한 칸을|가리키는 파란 화살표와, 위로 한 칸을|가리키는 빨간 화살표를 그리겠습니다.',
  9:'이번에는 빨간 화살표의 길이와|방향을 그대로 유지한 채, 시작점만|파란 화살표 끝으로 옮겨 보겠습니다.',
  16:'그래서 한 변을 절반으로 줄인 만큼,|변환된 화면을 기준점 중심으로|두 배 확대하겠습니다.',
  20:'한 번 더 줄이고,|다시 두 배 확대해 보겠습니다.',
  27:'두 화살표를 다시 기준점에 놓고,|끝점을 살펴보죠.',
  32:'두 화살표가 한 열씩 자리를 잡으니,|행렬이 나타납니다.',
  34:'처음에 오른쪽으로 한 칸,|위로 한 칸 움직였으니, 첫 번째 열과|두 번째 열을 한 번씩 더합니다.',
  38:'오른쪽으로 두 칸, 위로 한 칸이라면|첫 번째 열만 두 배로 늘려서|더하면 됩니다.',
  39:'이렇게 두 열을 얼마씩 더할지 정하면,|다른 방향의 작은 움직임도|예측할 수 있습니다.'}
 if j in manual:
  v=manual[j].split('|')
  assert ' '.join(v)==s and max(map(width,v))<881,(j,v)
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
def width(s):return font(46,0).getlength(s)
cues=[];lines=[[]];stamps=[]
for j,b in enumerate(srt.strip().split('\n\n'),1):
 k,stamp,*words=b.splitlines();assert int(k)==j
 a,end=map(seconds,stamp.split(' --> '));text=' '.join(words)
 cues.append((j,a,end,text));stamps.append(stamp)
 lines.append(wrap(text))
ts=[0]+[v[1] for v in cues]+[end]
assert len(cues)==41 and all(0<=round((b[1]-a[2])*1000)<=1 for a,b in zip(cues,cues[1:]))
assert max(map(len,lines))<=3
frames=round(end*30)
assert frames==4716
def save_script():
 (home/'timing.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2),encoding='utf8')
 content=''.join(f'{j}\n{s}\n'+'\n'.join(lines[j])+'\n\n' for j,s in enumerate(stamps,1))
 for dest in (home/'captions.srt',ex/'jacobian01.srt'):dest.write_text(content,encoding='utf-8-sig')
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
def F(x,y):return (2*x+y+.5*y*y,x+2*y+.5*x*x+x*y)
def transform(x,y,h,k=1):
 # k interpolates from identity. h=0 is the exact limit of F(hv)/h.
 return x+k*(x+y+.5*h*y*y), y+k*(x+y+h*(.5*x*x+x*y))
def params():
 k=1-step(2,.01,.95)+tween(5,.26,6,.82)
 # One factor for the input patch, another for the physical screen zoom.
 shrink=tween(13,.43,14,.66)+step(20,.01,.37)+step(22,.01,.38)
 zoom=step(16,.37,.94)+step(20,.41,.91)+step(22,.41,.89)
 h=2**(-shrink)*(1-tween(23,.34,25,.66))**2
 z=2**(zoom-shrink)
 return k,h,z,zoom
def setup():
 global k,h,z,zoom,origin,scale,p0,blue,red,yellow,pred,Q
 k,h,z,zoom=params()
 focus=tween(23,0,25,.8)
 wide=tween(37,.62,38,.37)
 origin=(ler(290,199,k)-60*wide,ler(924,1048,k)-35*wide+22*focus)
 scale=ler(388,151,k)+52*focus-54*wide
 def Q(x=0,y=0):return origin[0]+x*scale,origin[1]-y*scale
 p0=Q();blue=P(1,0);red=P(0,1);yellow=P(1,1)
 pred=tuple(a+b-o for a,b,o in zip(blue,red,p0))
def P(x,y):
 a,b=transform(x,y,h,k)
 return Q(z*a,z*b)
def grid():
 c.save();c.rectangle(49,290,968,864);c.clip()
 # Fixed Cartesian measuring grid. Faint blue curves form the surrounding warped mesh.
 for j in range(-3,9):
  l=Q(j,0)[0];r=Q(0,j)[1]
  for a,b in [((l,290),(l,1154)),((49,r),(1017,r))]:
   ln(a,b,M if j==0 else D,2.6 if j==0 else 1.6,.65 if j==0 else .78)
  if j!=0 and 90<l<976 and not (27<=i<=31 or i>=35):num(l,p0[1]+38,j,M,30,.85)
  if j!=0 and 347<r<1115:num(p0[0]-31,r,j,M,30,.85)
 # Fixed-domain grid during the first reduction, progressively re-centred on the patch.
 intensity=(.93-.54*step(7)+.5*step(23)-.89*step(27))*max(0,k)
 v=np.linspace(-1.06,4.1,96)
 for a in (np.arange(-1,4.01,.25) if intensity>.001 else []):
  for b,d in [(a,v),(v,a)]:
   x,y=transform(b,d,h/z,k)
   pts=list(zip(origin[0]+scale*x,origin[1]-scale*y))
   path(pts,'71aaca',2.35 if a%1==0 else 1.6,(.78 if a%1==0 else .39)*intensity*clamp((a+1.1)*2))
 if i<7:
  for x in np.arange(-.5,2.6,.5):
   for y in np.arange(-.5,2.6,.5):
    dot(P(x,y),4.4,'8bbcdf',.7*(1-step(6,.5,1))*(.35+.65*k))
 c.restore()
def outline():
 v=np.linspace(0,1,48)
 return [P(x,y) for x,y in [*((s,0) for s in v),*((1,s) for s in v),*((1-s,1) for s in v),*((0,1-s) for s in v)]]
def square():
 edge=outline()
 show=1-.78*step(27)+.39*step(33)-.61*step(38,0,.27)
 path(edge,'70bccc',1,.14*show,True)
 path(edge+[edge[0]],'96e6e2',5,.94*show)
 if 5<=i<=7:
  for j,hue in [(0,X),(3,Y)]:
   path(edge[j*48:(j+1)*48],hue,8,1-step(7,.4,1))
 if i in (13,14,15,16):
  v=step(13,0,.25)*(1-step(16,.32,.9))
  path([Q(*F(x,y)) for x,y in [
   *((s,0) for s in np.linspace(0,1,45)),*((1,s) for s in np.linspace(0,1,45)),
   *((1-s,1) for s in np.linspace(0,1,45)),*((0,1-s) for s in np.linspace(0,1,45))]],M,3,.63*v,dash=True)
 if 23<=i<=26:
  for j in (0,1,2,3):
   a,b=[blue,red,blue,red][j], [p0,yellow,yellow,p0][j]
   ln(a,b,W,3,.72*glow(tween(23,0,25,1)),dash=True)
 for p in (red,blue):
  dot(p,10,B,show);circle(p,9,W,3,show)
def first_vectors():
 v=1-step(2,.04,.46)+step(3,.09,.47)-step(5,0,.3)+step(7,.08,.58)
 w=1-step(2,.04,.46)+step(3,.5,.93)-step(5,0,.3)+step(7,.4,.9)
 move=step(9,.27,.91)-step(13,.04,.38)+step(17,.23,.79)-step(23,0,.55)+step(26,.15,.77)-step(27,.03,.8)
 vec(p0,mix(p0,blue,v),X,11,v)
 vec(p0,mix(p0,red,w),Y,11,w*(1-.7*move))
 if move>0:
  a,b=mix(p0,blue,move),mix(red,pred,move)
  ln(red,b,Y,2,.46,dash=True)
  vec(a,b,Y,11,clamp(move*6))
  dot(a,7,W,move)
 if i==8:spot2=mix(p0,blue,step(8,.04,.92));dot(spot2,23,X,.21);dot(spot2,9,W)
 if i==1:
  # Follow the two deformed edges toward the target before testing vector addition.
  q=step(1,.04,.81)
  for pt,col in [(P(q,1),X),(P(1,q),Y)]:
   dot(pt,22,col,.23*glow(q));dot(pt,9,col,glow(q))
  halo(pred,step(1,.56,.97),W)
  ln(red,pred,X,4,.75*step(1,.26,.57),dash=True)
  ln(blue,pred,Y,4,.75*step(1,.33,.68),dash=True)
  num(pred[0]+35,pred[1]+21,'?',W,67,step(1,.55,.79))
 dot(p0,13,B);dot(p0,8,W)
 spot(yellow,1-step(2,.1,.75)+step(4,.13,.48))
 for j in [1,4,11,18,21,25,26]:halo(yellow,step(j,.13,.84))
 if i<=5:
  v=step(3,.19,.53)-step(5,0,.26)
  label((p0[0]+blue[0])/2,p0[1]+71,'1칸',X,40,v)
  label(p0[0]-74,(p0[1]+red[1])/2,'1칸',Y,40,step(3,.66,.97)-step(5,0,.26))
 if 14<=i<=16:
  a=step(14,.21,.94)*(1-step(16,.14,.52))
  # Trace the shrinking distance between points even before enlargement.
  for pt,col in ((blue,X),(red,Y),(yellow,G)):
   circle(pt,24+10*glow(f()),col,3,a)
  if i==15:halo(pred,step(15,.16,.94),W)
 if 10<=i<24:
  a=step(10,0,.33)*(1-step(23,0,.45))
  delta=step(11,.41,.94)*a
  x,y=pred;top=yellow[1]
  ln(pred,yellow,G,4,delta,dash=True)
  dot(pred,16,B,a);circle(pred,13,W,5,a)
  spot(yellow)
  label(x+70,y+41,'예측',W,34,a*(1-step(13,.1,.38)))
  label(x-70,top-41,'실제',G,34,delta*(1-step(13,.1,.38)))
  if delta:
   v=window(12,13)+window(18,20)+window(21,22)+step(22,.85,.99)-step(23,0,.23)
   if i in (12,18,19,21,22,23):
    val='1' if i==12 else '1/2' if i<21 else '1/4' if i==21 else '1/8'
    tx=x+138;ty=(top+y)*.5
    box(tx,ty,99,64,B,.89*v)
    num(tx,ty,val,G,43,v)
   for y0 in [y,top]:ln((x+26,y0),(x+86,y0),G,3,delta)
   ln((x+74,y),(x+74,top),G,4,delta)


def mini(x,y,size,h,v=1):
 # Input at a fixed scale, with a reference outline of the original patch.
 corner=(x-size/2,y+size/2)
 def at(a,b):return (corner[0]+size*a,corner[1]-size*b)
 for j in (0,.5,1):
  ln(at(0,j),at(1,j),M,2,.58*v)
  ln(at(j,0),at(j,1),M,2,.58*v)
 pts=[at(0,0),at(h,0),at(h,h),at(0,h),at(0,0)]
 path(pts,X,2,.15*v,True);path(pts,W,3,v)
 ln(pts[0],pts[1],X,7,v);ln(pts[0],pts[3],Y,7,v);dot(pts[2],9,G,v)
def intro():
 if i<=4:
  a=1-step(2,0,.7)
  for dx,col in [(-220,X),(0,Y)]:
   vec((510+dx-34,1314+35),(510+dx+34,1314-35) if col==X else (510+dx+5,1314-58),col,9,a)
  num(392,1314,'+',M,53,a);num(635,1314,'→',M,58,a)
  dot((752,1314),19,G,a)
  v=step(2,.38,1)
  label(264,1237,'가로',M,34,v);label(744,1237,'세로',M,34,v)
  vec((205,1352),(205+135*step(3,.06,.5),1352),X,9,v)
  vec((744,1411),(744,1411-126*step(3,.5,.92)),Y,9,v)
  num(506,1354,'+',M,54,step(3,.33,.6))
  return
 if i<=7:
  # Show the actual components of the map alongside the moving patch.
  v=step(5,.01,.23)*(1-step(7,.65,.99))
  num(251,1314,'F(x, y) =',W,55,v)
  bracket(410,898,1313,90,v)
  num(651,1270,'2x + y + y²/2',X,52,v)
  num(651,1357,'x + 2y + x²/2 + xy',Y,48,v)
  return
 if i<=11:
  a=step(8,0,.22);w=step(9,.08,.76)
  label(500,1216,'두 화살표를 이어 붙이면',M,35,a)
  vec((215,1372),(354,1281),X,9,a)
  num(443,1330,'+',W,53,a)
  vec((551,1398),(634,1254),Y,9,w)
  num(717,1330,'=',W,53,w)
  num(820,1330,'?',M,58,w*(1-step(10,0,.25)))
  circle((820,1330),17,W,6,step(10,.1,.46))
  return
 if i<=22:
  a=step(12,0,.26)
  mini(164,1318,156,h,a)
  label(161,1450,'입력',M,32,a)
  ln((315,1210),(315,1451),D,2,a)
  label(453,1255,'화면 배율',M,32,a)
  val=2**zoom
  num(453,1356,'× '+(str(round(val)) if abs(val-round(val))<.001 else f'{val:.1f}'),W,53,a)
  # Each reference bar uses exactly the same scale.
  for n,j in enumerate((12,18,21,22)):
   v=step(j,.12,.65) if j!=22 else step(j,.76,.98)
   x=617+n*90
   height=166/(2**n)
   box(x,1397-height/2*v,28,height*v,G,(1 if n==0 else .95)*v)
   num(x,1440,['1','1/2','1/4','1/8'][n],G,37,v)
  label(757,1197,'확대 후 오차',M,31,a)
  ln((580,1397),(931,1397),M,2,a)
  return
 v=1-step(27,0,.4)
 mini(221,1323,155,1,v)
 num(469,1325,'→',M,71,v)
 pts=[(575,1411),(783,1342),(867,1224),(659,1293),(575,1411)]
 path(pts,'95d8cf',4,v)
 vec(pts[0],pts[1],X,8,v)
 shift=step(26,.12,.78)
 vec(mix(pts[0],pts[1],shift),mix(pts[3],pts[2],shift),Y,8,v)
def bracket(l,r,y,sz,v=1,col=W):
 for x,d in [(l,1),(r,-1)]:
  path([(x+d*21,y-sz),(x,y-sz),(x,y+sz),(x+d*21,y+sz)],col,5,v)
def tick_label(p,s,h,v):
 if v<=0:return
 dot(p,34,B,v*.92);num(*p,s,h,52,v)
def matrix():
 # Keep the zoomed frame and project each vector onto Cartesian axes.
 e=step(33,.18,.86);double=step(38,.32,.78)-step(40,.02,.59)
 matx=490-221*e
 my=1322
 for j,(col,tip,pair,start) in enumerate(((X,blue,(2,1),28),(Y,red,(1,2),30))):
  active=step(start,0,.15)-step(start+1,.1,.82)
  destx=matx+(-54 if not j else 54)
  vec(p0,tip,col,11,1-.62*double*(1-j))
  if active>0:
   corner=(tip[0],p0[1])
   A=step(start,.08,.51);H=step(start,.52,.89)
   # Horizontal and vertical distances with ticks.
   for a,b,r in [(p0,corner,A),(corner,tip,H)]:
    ln(a,mix(a,b,r),col,5,active,dash=True)
    dot(mix(a,b,r),7,col,active*r)
  for row,value in enumerate(pair):
   v=step(start,.24+.39*row,.46+.39*row)
   pt=[((tip[0]+p0[0])/2,p0[1]+41),(tip[0]+48,(tip[1]+p0[1])/2)][row]
   amt=step(start+1,.24-.2*row,.92-.24*row)
   endpt=(destx,my+row*96-48)
   x,y=mix(pt,endpt,amt)
   x+=sin(pi*amt)*((137 if row else 90) if j else (-75 if row else 85))
   if j and row==0:x+=90*glow(amt)
   if v>0:
    dot((x,y),34,B,.93*v*(1-amt))
    num(x,y,value,col,round(51+22*amt),v)
  if start<=i<=32:
   label(destx,1181,'가로' if j==0 else '세로',col,33,(step(start+1,.81,.99)-step(32,0,.27))*(1-step(31,0,.19)+step(31,.79,.98)))
 dot(p0,13,B);dot(p0,8,W)
 bracket(matx-126,matx+126,my,106,step(32,.1,.63))
 if i<33:
  spot(yellow,1-.66*step(27))
  return
 a=step(34,.02,.27);v=step(34,.38,.85)
 bracket(455,596,my,106,a,M)
 transition=1-.91*glow(double)
 if 38<=i<=40:
  box(214,1322,95,199,X,.24*glow(double))
 num(526,1274,2 if double>=.5 else 1,X,66,a*transition)
 num(526,1370,1,Y,66,a)
 num(660,my,'=',W,66,v)
 bracket(728,870,my,106,v,G)
 if i>=35:
  for row,j in enumerate([35,36]):
   amt=step(j,.05,.85)
   yy=my-48+96*row
   hi=glow(step(j))
   box(267,yy,209,90,G,.16*hi)
   for col,x in zip((X,Y),(215,323)):
    dot(mix((x+27,yy-24),(798,yy),amt),10,col,hi)
   num(799,yy,([5,4] if double>.5 else [3,3])[row],G,66,step(j,.58,.89)*transition)
 bx=(2+2*double,1+double)
 if double>0:
  vec(blue,Q(*bx),X,11,double)
  vec(p0,blue,X,11,double)
  circle(blue,10,W,3,double)
 amount=step(34,.48,.91)
 tip=Q(bx[0]+1,bx[1]+2)
 vec(Q(*bx),mix(Q(*bx),tip,amount),Y,11,amount)
 if i>=35:
  start=Q();corner=Q(bx[0]+1,0)
  sx=step(35,.05,.74);sy=step(36,.05,.74)
  ln(start,mix(start,corner,sx),G,5,.94,dash=True)
  ln(corner,mix(corner,tip,sy),G,5,.94,dash=True)
  tick_label(((corner[0]+p0[0])/2,p0[1]+39),5 if double>.5 else 3,G,sx*transition)
  tick_label((corner[0]+49,(corner[1]+tip[1])/2),4 if double>.5 else 3,G,sy*transition)
 spot(tip,.35+.65*step(33,.23,.75))
 halo(tip,step(37,0,.92))
 if i>=37:
  # Converging sample points from several scales.
  v=glow(f()) if i==37 else 0
  for m0 in [.5,.25,.125,.0625]:
   q=m0*(1-f()) if i==37 else 0
   dot(Q(3+q*.5,3+1.5*q),11,G,.85*v)
  if i in (39,40):
   # Follow the two summands in order.
   v=step(39,.04,.9)
   if i==39:
    pt=mix(p0,Q(*bx),1.5*v) if v<2/3 else mix(Q(*bx),tip,3*v-2)
    dot(pt,24,W,.23);dot(pt,9,W)
  if i>=40:
   a=step(40,.51,.92)
   label(270,1175,'야코비 행렬',G,39,a)
   box(270,1320,231,204,G,.09*a)
   for j,col in enumerate((X,Y)):
    p=[blue,red][j]
    circle(p,19,col,5,a)
def header():
 titles=[(1,'두 화살표로 위치를 예측할 수 있을까?'),(2,'두 화살표와 노란 점'),(5,'격자에 함수를 적용하면'),(8,'두 화살표의 합'),(12,'예측과 실제의 차이'),(13,'한 변을 절반으로'),(16,'줄인 만큼 다시 확대하면'),(20,'같은 눈금에서 비교한 오차'),(23,'곡선이 직선에 가까워질 때'),(27,'두 화살표의 좌표'),(32,'두 벡터를 한 열씩'),(33,'행렬로 위치 예측하기'),(38,'다른 방향으로 움직이면'),(40,'한 점에서의 선형 변환')]
 j=bisect_right([a for a,b in titles],i)-1
 v=step(titles[j][0],0,.19) if j else 1.
 label(493,112,'공간을 무한히 확대하면',M,38)
 for n,o in [(j-1,1-v),(j,v)]:
  s=titles[n][1]
  label(496,209,s,W,min(63,int(895/font(62,0).getlength(s)*62)),o)
 ln((80,274),(934,274),D,2);ln((80,274),(80+854*t/end,274),G,3)
def frame(sec):
 global i,u,t
 clock.set_value(sec);t=clock.get_value()
 i=bisect_right(ts,t)-1;u=(t-ts[i])/(ts[i+1]-ts[i])
 ink(B);c.paint();header();setup();grid();square()
 if i<=26:first_vectors();intro()
 else:
  if i==27:intro()
  matrix()
 ln((76,1494),(936,1494),D,2)
 for j,line in enumerate(lines[i]):
  label(501,1615+(j-(len(lines[i])-1)/2)*61,line,W,46)
 c.get_target().flush()
def check(choices):
 im=Image.new('RGB',(4*306,544*ceil(len(choices)/4)))
 for idx,no in enumerate(choices):
  j=int(no);frame(ler(ts[j],ts[j+1],no-j or .8))
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((306,544)),(306*(idx%4),544*(idx//4)))
 im.save(work/'preview.jpg',quality=95)



class JacobianShort:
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
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',str(ex/'jacobian01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([1,3,6,9.57,12,16,18,22.99,29.53,31.58,32,38])
 else:JacobianShort().render()
