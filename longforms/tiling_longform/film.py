from manim import Scene,Camera,ValueTracker,linear,config
from PIL import Image,ImageDraw,ImageFont
import cairo, numpy as np, av, sys,os,math,itertools,bisect
from pathlib import Path
from functools import lru_cache
os.chdir(Path(__file__).parent)
BG='#091119'; W='#eff4ff'; D='#96aabe'; G='#304154'; A='#549fff'; B='#ff9c52'; C='#5de6ae'; P='#ad90ff'; Y='#ffdb70'; H='#64ddfa'
rows=[line.split(' ',1) for line in Path('script.txt').read_text(encoding='utf-8-sig').splitlines() if line]
ends=[0]+[int(r[0]) for r in rows]
import json
design=json.loads(Path('design.json').read_text())
assert len(ends)==len(design) and all(a<b for a,b in zip(ends,ends[1:]))
cuts=[ends[design.index(v)] for v in [0,73,116,182,248,306,337,398,442,482]]
def design_time(v):
 i=min(len(ends)-2,bisect.bisect_right(ends,v)-1)
 return min(481.999,design[i]+(design[i+1]-design[i])*(v-ends[i])/(ends[i+1]-ends[i]))
names=['행렬 곱셈과 타일링','세 번째 좌표','곱셈의 그림자','데이터 재사용','타일의 모양','임의의 연산 집합','데이터 이동의 하한','GPU의 메모리 계층','계산량과 이동량']
def clamp(x):return max(0,min(1,x))
def smooth(x):
 x=clamp(x);return x*x*(3-2*x)
def f(a,b):return smooth((t-a)/(b-a))
def mix(a,b,q):return a+(b-a)*q
@lru_cache(None)
def rgb(c):return tuple(int(c[k:k+2],16)/255 for k in (1,3,5))
def ink(c,o=1):ctx.set_source_rgba(*rgb(c),clamp(o))
def line(p,q,c=D,w=3,o=1):
 ink(c,o);ctx.set_line_width(w);ctx.move_to(*p);ctx.line_to(*q);ctx.stroke()
def rect(x,y,w,h,c,o=1):
 ink(c,o);ctx.rectangle(x,y,w,h);ctx.fill()
def dot(x,y,r,c,o=1):
 ink(c,o);ctx.arc(x,y,r,0,6.284);ctx.fill()
@lru_cache(1024)
def glyph(s,z,c,m):
 font=ImageFont.truetype('cambria.ttc' if m else 'malgunbd.ttf',z,index=int(m))
 if m and 'ᐟ' in s:
  i=s.index('ᐟ')
  base=glyph(s[:i-1],z,c,m);power=glyph(s[i-1:i+2].replace('ᐟ','/').translate(str.maketrans('¹²³','123')),int(z*.61),c,m)
  tail=glyph(s[i+2:],z,c,m)
  g=cairo.ImageSurface(cairo.FORMAT_ARGB32,base.get_width()+power.get_width()+tail.get_width(),base.get_height()+14)
  tmp=cairo.Context(g)
  for src,x,y in [(base,0,14),(power,base.get_width()-3,0),(tail,base.get_width()+power.get_width(),14)]:
   tmp.set_source_surface(src,x,y);tmp.paint()
  return g
 a,b,d,e=font.getbbox(s)
 im=Image.new('RGBA',(d-a+6,e-b+6));ImageDraw.Draw(im).text((3-a,3-b),s,font=font,fill=c)
 return cairo.ImageSurface.create_for_data(bytearray(im.convert('RGBa').tobytes('raw','BGRa')),cairo.FORMAT_ARGB32,*im.size)
def txt(s,x,y,z=44,c=W,m=False,o=1,width=1750):
 if o<=0:return
 g=glyph(str(s),z,c,m);w,h=g.get_width(),g.get_height()
 ctx.save();ctx.translate(x,y);r=min(1,width/w);ctx.scale(r,r);ctx.set_source_surface(g,-w/2,-h/2);ctx.paint_with_alpha(clamp(o));ctx.restore()
def mathtext(s,x,y,z=58,c=W,o=1,width=1600):txt(s,x,y,z,c,True,o,width)
def side(title,*lines):
 txt(title,1480,290,45,W,width=760)
 for n,item in enumerate(lines):
  if len(item)==3:s,c,start=item;mathtext(s,1480,440+n*130,58,c,f(start,start+.65),740)
  else:s,c,start,_=item;txt(s,1480,440+n*130,34,c,False,f(start,start+.65),740)
class Matrix:
 def __init__(self,x,y,size,col,n=8,gap=0):
  self.x,self.y,self.size,self.col,self.n,self.gap=x,y,size,col,n,gap
 def pos(self,i,j):
  def d(i):return (i+.5-self.n/2)*self.size+(-1 if i<self.n/2 else 1)*self.gap/2
  return self.x+d(j),self.y+d(i)
 def draw(self,highlight=lambda i,j:False,alpha=.38):
  a=self.size*.91
  for i,j in itertools.product(range(self.n),repeat=2):
   x,y=self.pos(i,j);h=highlight(i,j)
   rect(x-a/2,y-a/2,a,a,h if isinstance(h,str) else self.col,1 if h else alpha)
def matrix_scene():
 gap=26*(f(13,16)-f(30,32)+f(44,47))
 mats=[Matrix(x,485,51,c,gap=gap) for x,c in zip([365,960,1555],[A,B,C])]
 q=min(7,int(8*f(36.6,42)));idx=min(63,int(64*f(1,6)))
 block=min(7,int(2*f(52,57.6)+6*f(58,65.6)))
 r,j,k=block//4,block//2%2,block%2
 for n,M in enumerate(mats):
  def sel(i,l):
   if t<13:return [i==idx//8,l==idx%8,i*8+l<=idx][n]
   if t<31:
    b0=int((t-13)*.62)%8;ri,cj,h=b0//4,b0//2%2,b0%2
    return (i//4,l//4)==[(ri,h),(h,cj),(ri,cj)][n]
   if t<36:return n<2
   if t<44:return [i==0 and l==q,l==0 and i==q,i==l==0][n] and Y or [i==0,l==0,False][n]
   if t<48:return n<2
   if 48<=t<52:
    if n==2:return i==l==0 and Y or i<4 and l<4
    if n==0 and i==0 or n==1 and l==0:
     v=l if n==0 else i
     return Y if (v//4==int(t>=50)) else True
   if t>=66:return True
   return (i//4,l//4)==[(r,k),(k,j),(r,j)][n] or (n==2 and i//4*2+l//4<block//2 and '#318d79')
  M.draw(sel,.22);mathtext('ABC'[n],M.x,190,61,M.col)
 mathtext('×',662,485);mathtext('=',1258,485)
 if t<13:
  mathtext('N²  ×  N   =   N³',960,813,66,P,f(1,4))
  txt('곱셈 수를 그대로 두고 더 빠르게 계산할 수 있을까?',960,914,36,W,o=f(7,9))
 elif t<31:
  txt('타일링' if t<17 else '같은 계산량, 다른 효율' if t<23 else '행렬 곱셈의 기하학',960,824,60,W)
  txt('TILING' if t<17 else '무엇이 달라질까?' if t<23 else '연산 공간에서 데이터 이동의 하한까지',960,921,35,H)
 elif t<36:mathtext('8 × 8',960,830)
 elif t<44:
  for l in range(8):
   x=400+l*160
   for n,(i,b) in enumerate([(0,l),(l,0)]):
    u,v=mats[n].pos(i,b);a=f(36+l*.59,37.1+l*.59)
    if a:dot(mix(u,x+68*n,a),mix(v,815,a),16,[A,B][n])
   if t>37+l*.59:mathtext('×',x+34,815,33)
   if l<7 and t>37.4+l*.59:mathtext('+',x+114,815,36,D)
  mathtext('C₁₁ = ∑ A₁ₖ Bₖ₁',960,926,52,C,f(41.5,43))
 elif t<48:mathtext('8 × 8    →    4 × (4 × 4)',960,843)
 elif t<66:
  sub='₁₂';a,b=sub[r],sub[j]
  if t<52:
   for z in range(8):
    x=368+z*155+(95 if z>=4 else 0)
    dot(x,815,17,A);dot(x+66,815,17,B);mathtext('×',x+33,815,33)
    if z not in (3,7):mathtext('+',x+110,815,33,D)
   mathtext('+',963,815,50)
   line((340,860),(935,860),Y if t<50 else D,5);line((1050,860),(1640,860),Y if t>=50 else D,5)
  else:mathtext(f'C{a}{b}  =  A{a}₁ B₁{b}  +  A{a}₂ B₂{b}',960,820,64)
  txt('내적을 두 부분으로 분리' if t<52 else f'블록 곱셈   {block+1} / 8',960,925,34,Y)
 else:
  mathtext('8³   =   8 × 4³   =   512',960,823,66,P)
  txt('분할로 무엇을 얻었을까?',960,921,36,W,o=f(69,70))
class Space:
 def __init__(self,x=576,y=529,s=46,angle=.72,dims=(8,8,8),gap=0):
  self.x,self.y,self.s,self.dims,self.gap=x,y,s,dims,gap
  a,b=math.sin(angle),math.cos(angle)
  self.axes=((-b,b*0+a*.48),(a,b*.48),(0,-.877))
 def p(self,i,j,k):
  x,y=self.x,self.y
  for v,d,(a,b) in zip((i,j,k),self.dims,self.axes):
   u=(v-d/2)*self.s;x+=a*u;y+=b*u
  return x,y
 def face(self,points,c,o=1,edge=BG,w=1.7):
  ctx.move_to(*points[0])
  for p in points[1:]:ctx.line_to(*p)
  ctx.close_path();ink(c,o);ctx.fill_preserve();ink(edge,.9);ctx.set_line_width(w);ctx.stroke()
 def voxel(self,i,j,k,c=P,o=1,d=1):
  a=[i,j,k]
  for l in range(3):
   if a[l]>=self.dims[l]/2:a[l]+=self.gap/self.s
   a[l]-=.5*self.gap/self.s
  self.box(a,(d,d,d),c,o)
 def box(self,a,d,c=P,o=1):
  pts=[self.p(*(a[l]+d[l]*((idx>>l)&1) for l in range(3))) for idx in range(8)]
  for face,h in [((1,3,7,5),.63),((2,3,7,6),.81),((4,5,7,6),1)]:
   self.face([pts[l] for l in face],c,h*o)
 def wire(self):
  for u in itertools.product([0,1],repeat=3):
   a=[i*j for i,j in zip(u,self.dims)]
   for l in range(3):
    if not u[l]:
     b=a.copy();b[l]=self.dims[l];line(self.p(*a),self.p(*b),D,2,.45)
 def grid(self,n=8,shade=None):
  for i,j,k in itertools.product(range(n),repeat=3):
   if min(n-1-i,n-1-j,n-1-k)==0 or self.gap and n//2-1 in (i,j,k):
    self.voxel(i,j,k,shade(i,j,k) if shade else P)
 def project(self,points,l,u=1,sparse=False):
  h=[1,0,2][l];c=[A,B,C][l];pairs={}
  for v in points:
   a=list(v);a[h]=0;pairs[tuple(a)]=v
  for a,v in pairs.items():
   b=list(a);b[h]=mix(v[h]+.5,-self.dims[h]*.84,u)
   ids=[z for z in range(3) if z!=h];ps=[]
   for r,s in [(0,0),(1,0),(1,1),(0,1)]:
    e=b.copy();e[ids[0]]+=r;e[ids[1]]+=s;ps.append(self.p(*e))
   if sparse:dot(*self.p(*(x+(.5 if idx!=h else 0) for idx,x in enumerate(b))),8,c)
   else:self.face(ps,c,.83)
  return len(pairs)
def points(n):return list(itertools.product(range(n),repeat=3))
def geometry():
 a=.78+.13*math.sin(t*.21)
 sp=Space(angle=a,gap=32*(f(109,113)-f(115,118)))
 if t<75:
  u=f(73,75)
  for i,j in itertools.product(range(8),repeat=2):
   p=Matrix(1555,485,51,C,gap=26).pos(i,j);q=sp.p(i+.5,j+.5,0)
   x,y=[mix(a,b,u) for a,b in zip(p,q)];d=46-18*u
   rect(x-d/2,y-d/2,d,d,Y if i==j==4 else C,1 if i==j==4 else 1-.65*u)
  txt('C₅₅',1480,430,65,C,True,u)
 elif t<81:
  for i,j in itertools.product(range(8),repeat=2):sp.box((i,j,-.11),(1,1,.11),C,1 if (i,j)==(4,4) else .32)
  n=int(8*f(75,80.5))
  for k in range(n):sp.voxel(4,4,k,Y if k==n-1 else P)
  side('결과 원소 하나',('C₅₅',C,73),('A₅ₖ × Bₖ₅',P,75),(f'k = {max(1,n)}',Y,75.3))
 elif t<87:
  for i,j in itertools.product(range(8),repeat=2):
   n=8 if i==j==4 else int(8*f(81+abs(i-4)*.42+abs(j-4)*.42,83.3+abs(i-4)*.42+abs(j-4)*.42))
   if not n:sp.box((i,j,0),(1,1,.1),C)
   for k in range(n):sp.voxel(i,j,k)
  side('내적 64개',('8 × 8 × 8',P,82),('512',W,85))
 elif t<116:
  h=1-f(100,104)+f(105,108)
  if h<1:sp.box((0,0,0),(8,8,8*h),P)
  else:sp.grid()
  if h<1:
   for i,j in itertools.product(range(8),repeat=2):sp.box((i,j,8*h),(1,1,.12),C,1-h)
  if t<100:
   for l in range(3):
    u=f(87+2*l,88.4+2*l);b=[8,8,0];b[l]=[0,0,8][l];b=[b[0],b[1],0] if l<2 else b;p=sp.p(8,8,0);q=sp.p(*b)
    line(p,(mix(p[0],q[0],u),mix(p[1],q[1],u)),[A,B,Y][l],7);mathtext("ijk"[l],q[0]+(-30 if l==1 else 30),q[1]+20,45,[A,B,Y][l],u)
   side('곱셈 하나의 좌표',('i     행',A,87,1),('j     열',B,89,1),('k     내적의 항',Y,91,1),('(i, j, k)   ↦   Aᵢₖ Bₖⱼ',W,94))
  elif t<109:side('합산' if t<105 else '연산 공간',('Cᵢⱼ = ∑ₖ Aᵢₖ Bₖⱼ',C,100),('반복 공간  ·  개념적 표현',D,105,1))
  else:side('블록 행렬 곱셈',('8³  =  8 × 4³',P,110),('정육면체 8개',W,113,1))
 elif t<143:
  sp.wire();l=0 if t<139 else 1 if t<141 else 2
  h=[1,0,2][l];v=[3,4,5];n=int(7*f(132,138)) if l==0 else int(7*f(139+2*(l-1),140.7+2*(l-1)))
  if t>=132:v[h]=n
  for r in range(8):
   b=v.copy();b[h]=r
   if t>=132 or b==v:sp.voxel(*b,Y if b==v else P,1 if b==v else .48)
  if t>=124:
   u=v.copy();u[h]=-6.72;line(sp.p(*(x+.5 for x in v)),sp.p(*(x+.5 if z!=h else x for z,x in enumerate(u))),H,3)
   sp.project([v],l,f(124,128))
  i,j,k=[x+1 for x in v]
  side('하나의 곱셈', (f'({i}, {j}, {k})',Y,121),([f'A({i}, {k})',f'B({k}, {j})',f'C({i}, {j})'][l],[A,B,C][l],124),(['j 방향으로 이동','i 방향으로 이동','k 방향으로 누적'][l],W,132,1))
 else:shadows()

def shadows():
 n=4 if 161<=t<165.5 else 8
 z=1-f(158,161) if t<164 else f(164,167)
 s=29*(1+z)/n*4
 sp=Space(555,557,s,.785+.09*math.sin(t*.31),(n,)*3)
 for l in range(3):
  u=f(143+1.35*l,144.9+1.35*l)
  if u:sp.project(points(n),l,u)
 sp.grid(n,lambda i,j,k:Y if t>=177 and i==n-1 and k==n-1 and j<=int(f(177,181)*7) else P)
 if t<155:side('세 좌표평면',('A   (i, k)',A,144),('B   (k, j)',B,146),('C   (i, j)',C,147.5))
 elif t<164:side('부피와 정사영', (f'{n}³ = {n**3}',P,155),(f'{n}² = {n**2}',H,159),('행렬별 서로 다른 원소',D,160,1))
 else:side('한 변의 길이   × 2',('4³  →  8³      × 8',P,167),('4²  →  8²      × 4',H,169.5),('입력 하나당  4회 → 8회',Y,177,1))
def draw(context,time):
 global ctx,t
 ctx=context;t=design_time(time);ctx.identity_matrix();ctx.scale(ctx.get_target().get_width()/1920,ctx.get_target().get_height()/1080)
 ink(BG);ctx.paint()
 ch=bisect.bisect_right(cuts,t)-1
 txt('%02d'% (ch+1),105,78,33,H);line((153,57),(153,99),G,3)
 title=names[ch];txt(title,188+glyph(title,34,W,False).get_width()/2,78,34,W)
 txt('M A T R I X    /    T I L I N G',1638,79,23,D)
 line((80,1026),(1840,1026),G,3);line((80,1026),(80+1760*t/482,1026),H,4)
 if t<73:matrix_scene()
 elif t<182:geometry()
 elif t<248:memory()
 elif t<306:optimize()
 elif t<337:irregular()
 elif t<398:bound()
 elif t<442:hierarchy()
 else:ending()
class FilmCamera(Camera):
 def capture_mobjects(self,mobjects,**kw):
  # Cairo ARGB32 on Windows is BGRA. Fast export uses native ordering.
  c=self.get_cairo_context(self.pixel_array)
  draw(c,min(self.clock.get_value(),getattr(self,"limit",ends[-1])))
  if not getattr(self,'fast',False):self.pixel_array[:,:,[0,2]]=self.pixel_array[:,:,[2,0]]
class Film(Scene):
 chapter=None
 def __init__(self,**kw):super().__init__(camera_class=FilmCamera,**kw)
 def construct(self):
  a,b=(0,ends[-1]) if self.chapter is None else cuts[self.chapter:self.chapter+2]
  self.camera.limit=b-1/config.frame_rate;self.camera.clock=ValueTracker(a);self.add(self.camera.clock)
  self.play(self.camera.clock.animate.set_value(b),rate_func=linear,run_time=b-a)
for idx in range(9):globals()['Chapter%d'%idx]=type('Chapter%d'%idx,(Film,),{'chapter':idx})
def export(idx):
 cam=FilmCamera(pixel_width=1920,pixel_height=1080);cam.fast=True;cam.clock=ValueTracker()
 a,b=cuts[idx:idx+2]
 with av.open('part%d.mp4'%idx,'w') as file:
  stream=file.add_stream('libx264',rate=30);stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p';stream.options={'preset':'veryfast','crf':'16','threads':'3'}
  for frame in range(a*30,b*30):
   cam.clock.set_value(frame/30);cam.capture_mobjects([])
   pic=av.VideoFrame.from_ndarray(cam.pixel_array,format='bgra')
   for packet in stream.encode(pic):file.mux(packet)
  for packet in stream.encode():file.mux(packet)
 print('done',idx,flush=True)
def preview(times):
 im=Image.new('RGB',(1440,270*((len(times)+2)//3)))
 for i,v in enumerate(times):
  surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080);draw(cairo.Context(surf),v)
  img=Image.frombuffer('RGBA',(1920,1080),surf.get_data(),'raw','BGRA',0,1).resize((480,270))
  im.paste(img,(i%3*480,i//3*270))
 im.save('check.jpg',quality=94)

class Memory:
 def __init__(self,x,y,w,c,n):self.mat=Matrix(x,y,w,c,n)
 def move(self,src,i,j,u,di=0,dj=0):
  a,b=src.pos(i+di,j+dj);x,y=self.mat.pos(i,j)
  if 0<u<1:
   line((a,b),(x,y),H,1.6,.35);dot(mix(a,x,u),mix(b,y,u),9,H)
  elif u>=1:rect(x-17,y-17,34,34,self.mat.col)
def memory():
 if t<202:
  slow=[Matrix(x,363,38,c) for x,c in zip([309,764],[A,B])]
  n=min(511,int(512*f(193,201)));i,j,k=n//64,n//8%8,n%8
  txt('느린 메모리',536,158,35,D)
  for z,M in enumerate(slow):
   a,b=[(i,k),(k,j)][z];M.draw(lambda r,l:t>=193 and r==a and l==b and Y,.69)
   if t>=186:
    x=426+220*z;rect(x-40,693,80,80,G);txt('AB'[z],x,733,39,M.col,True)
    if t>=193:
     p=M.pos(a,b);line(p,(x,733),H,3,.64)
     u=((t-193)*3)%1;dot(mix(p[0],x,u),mix(p[1],733,u),13,H)
  txt('빠른 메모리',536,858,35,H,o=f(185,187))
  if t<193:side('두 메모리',('큰 용량  ·  느린 접근',D,182,1),('작은 용량  ·  빠른 접근',H,186,1),('8 × 8',W,189))
  else:side('매번 두 입력을 로드', (f'{n+1:,}  ×  2',P,193),(f'{2*(n+1):,}',H,196),('입력 원소 로드 수',D,196,1),('캐시와 요청 병합 제외',D,199,1))
 elif t<207:
  sp=Space(545,530,47,.71,gap=61*f(202,206));sp.grid()
  side('타일로 분할',('8 × 8 × 8',P,202),('8 × (4 × 4 × 4)',Y,204))
 elif t<225:
  step=clamp((t-220)/4.65)*7
  b=min(7,math.ceil(step));r,j,k=b//4,b//2%2,b%2
  txt('입력 행렬',283,164,34,D);txt('빠른 메모리',813,164,34,H)
  for z,(a,d) in enumerate([(r,k),(k,j)]):
   y=380+379*z;src=Matrix(281,y,36,[A,B][z],gap=14)
   src.draw(lambda i,l:i//4==a and l//4==d,.21)
   target=Memory(812,y,42,src.col,4);target.mat.draw(alpha=.16)
   for i,l in itertools.product(range(4),repeat=2):
    u=f(207+2.5*z+.21*i+.09*l,208.6+2.5*z+.21*i+.09*l) if not b else smooth((step-b+1)*2.5)
    target.move(src,i,l,u,4*a,4*d)
   if 214<=t<220:
    h=min(3,int(f(214,219.5)*4))
    for m in range(4):
     p=target.mat.pos(*[(m,h),(h,m)][z]);dot(*p,13,Y)
     for v in range(4):
      q=Matrix(1460,519,70,C,4).pos(*[(m,v),(v,m)][z])
      line(p,q,src.col,1.8,.33)
      w=((t-214)*1.7)%1;dot(mix(p[0],q[0],w),mix(p[1],q[1],w),5,Y)
  if t<214:side('입력 타일 한 쌍',('4 × 4 = 16',A,207),('4 × 4 = 16',B,210),('16 + 16 = 32',H,212))
  elif t<220:
   Matrix(1460,519,70,C,4).draw(alpha=.25+.16*h)
   txt('부분합 누적',1460,247,41,C);mathtext(f'16 × {h+1} = {16*(h+1)}',1460,810,59,Y)
  else:
   Matrix(1460,519,51,C,8,15).draw(lambda i,l:(i//4*2+l//4<b//2 or (i//4,l//4)==(r,j) and (C if k else '#387b68')),.13)
   txt('결과 행렬 C',1460,200,42,C);txt(f'누적한 타일   {b+1} / 8',1460,856,39,Y)
 else:
  sp=Space(504,511,43,.74+.08*math.sin(t*.42),gap=49)
  count=min(8,int(f(225,229)*8))
  sp.grid(8,lambda i,j,k:P if i//4*4+j//4*2+k//4<count else G)
  txt('곱셈  512회',504,929,36,P)
  if t<236:
   txt('입력 원소 로드',1390,251,45)
   for l,(n,c) in enumerate([(1024,D),(32*count,H)]):
    rect(1040,410+l*180,652*n/1024,41,c);txt(f'{n:,}',1775,430+l*180,36,c)
   mathtext(f'{count} × 32 = {32*count}',1390,760,57,H)
   txt('기존의 1/4',1390,896,43,Y,o=f(231,234))
  else:side('입력 원소 로드',('(N / T)³',P,236),('×  2T²',H,239),('=  2N³ / T',Y,242),('T가 N의 약수인 경우',D,244,1))
def optimize():
 u=f(248,255)
 if t<263:
  n=int(4+4*u);sp=Space(537,509,48,.75,(n,)*3);sp.grid(n)
  rect(252,891,570,19,G);rect(252,891,570*n*n/64,19,H if n<=6 else B)
  line((572,873),(572,928),Y,5)
  side('크기를 계속 키운다면?',(f'T = {n}',P,248),(f'3T² = {3*n*n}',H,252),('용량  S = 108',Y,254,1),('같은 용량에서 최대 부피는?',W,257,1))
  return
 q=f(263,267)-f(284,290)
 if 275<=t<283:q=1-.53*math.sin(math.pi*f(275,283))
 x,y,z=6+3*q,6-2.6*q,6+q
 r=(108/(x*y+y*z+x*z))**.5;x*=r;y*=r;z*=r
 sp=Space(540,503,47,.73+.12*math.sin(.48*t),(x,y,z))
 sp.box((0,0,0),(x,y,z))
 for ids,c,s in [((1,3,7,5),B,'yz'),((2,3,7,6),A,'xz'),((4,5,7,6),C,'xy')]:
  ps=[sp.p(*[v*((idx>>l)&1) for l,v in enumerate((x,y,z))]) for idx in ids]
  sp.face(ps,c,.93);mathtext(s,*np.mean(ps,axis=0),53,BG)
 txt('부피',341,906,34,D);mathtext(f'{x*y*z:.1f}',504,906,52,P);mathtext('S = 108',777,906,49,Y)
 if t<283:side('직육면체 타일',('V = xyz',P,267),('S = xy + yz + xz',H,270),('저장 공간 고정',D,275,1),('V  →  max',Y,279))
 elif t<298:side('산술평균과 기하평균',('S / 3  ≥  (xy · yz · xz)¹ᐟ³',W,283),('V²  ≤  (S / 3)³',P,285.6),('x = y = z',Y,288),('세 행렬의 원소당 비용 동일',D,292,1))
 else:side('정육면체의 부피',('3T²  ≤  S',H,298),('T  ≤  √(S / 3)',W,300),('V  ≤  (S / 3)³ᐟ²',P,302),('V  ∝  S³ᐟ²',Y,304))
def irregular():
 sp=Space(550,549,34,.76+.073*math.sin(t*.36),(6,)*3)
 pool=points(6);rng=np.random.default_rng(731);rng.shuffle(pool)
 pts=pool[:round(216-182*f(306,312)+17*f(329,336))]
 sp.wire()
 counts=[]
 for l in range(3):
  u=f(313+l,315.6+l)
  if u:counts.append(sp.project(pts,l,u,True))
 for a in sorted(pts,key=sum):
  p=sp.p(*(x+.5 for x in a));dot(*p,12,P);dot(p[0]-3,p[1]-4,4,W,.78)
 if len(counts)<3:side('임의의 점 집합 F',(f'|F|  =  {len(pts)}',P,306),('서로 다른 좌표만 세기',H,312,1))
 else:
  a,b,c=counts;assert len(pts)**2<=a*b*c
  for i,(col,v) in enumerate(zip([A,B,C],counts)):mathtext('ABC'[i]+'   '+str(v),1260+i*205,414,49,col)
  txt('루미스–휘트니 부등식' if t>=325 else '세 정사영의 크기',1465,265,43)
  mathtext(f'{len(pts)}²  ≤  {a} × {b} × {c}',1465,567,56,W,f(318,322))
  mathtext('|F|²  ≤  |A| · |B| · |C|',1465,711,54,P,f(322,325))
  mathtext('|F|  ≤  ((|A| + |B| + |C|) / 3)³ᐟ²',1465,846,47,Y,f(330,334),815)

def bound():
 if t<375:
  txt('고전적 행렬 곱셈  ·  2계층 메모리',550,193,35,D)
  Matrix(307,428,28,A,10).draw(alpha=.6);Matrix(800,428,39,H,4).draw(alpha=.85)
  txt('느린 메모리',307,637,33,D);txt('빠른 메모리  S',800,637,33,H)
  q=f(340,346)*6 if t<346 else 2+f(354,363)*3
  for r in range(4):
   u=(t*.65+r*.25)%1
   line((470,410+36*(r%2)),(686,410+36*(r%2)),G,2)
   dot(mix(470,686,u if r%2 else 1-u),410+36*(r%2),8,H)
  for i in range(6):
   x=130+i*144
   rect(x,775,135,59,G);rect(x,775,135*clamp(q-i),59,H if i!=int(q) else Y)
   mathtext('S',x+67,805,37,BG if q>=i+1 else W)
  txt('구간당 이동량  S   ·   마지막 구간 제외',553,909,30,D,o=f(340,343))
  if t<354:side('계산을 구간으로 나누기',('시작 시 보유량  ≤  S',H,338,1),('구간 중 이동량  ≤  S',H,342,1),('|A| + |B| + |C| = O(S)',W,346),('|F| = O(S³ᐟ²)',P,350))
  elif t<369:side('구간 수와 이동량',('N³  /  O(S³ᐟ²)',P,354),('×  S',H,359),('Q = Ω(N³ / √S)',Y,363),('행렬이 빠른 메모리보다 큰 경우',D,365,1))
  else:side('데이터 이동의 하한',('Q = Ω(N³ / √S)',Y,363),('J. W. Hong  ·  H. T. Kung',W,369),('1981',H,371),('I/O Complexity: The Red-Blue Pebble Game',D,372,1))
 else:
  sp=Space(540,495,45,.78+.1*math.sin(t*.37),gap=43*(1-f(390,396)))
  sp.grid(8,lambda i,j,k:Y if i<4 and j>=4 and k>=4 else P)
  txt('출력까지 포함한 원소 이동량',540,924,34,D)
  if t<391:side('타일링의 이동량',('Q = 2N³ / T + N²',H,375),('3T² ≤ S',W,379),('T = Θ(√S)',P,382),('Q = O(N³ / √S + N²)',Y,386))
  else:side('하한과 같은 증가율',('Ω(N³ / √S + N²)',P,391),('O(N³ / √S + N²)',H,392),('Q = Θ(N³ / √S + N²)',Y,394),('입력 읽기와 결과 쓰기 포함',D,395,1))
def hierarchy():
 levels=[(273,13,18,A,'전역 메모리'),(955,8,24,H,'공유 메모리'),(1605,4,36,Y,'레지스터')]
 if t>=435:
  sp=Space(553,529,46,.81+.13*math.sin(.47*t),gap=47*f(435,440));sp.grid()
  side('GPU의 타일 선택',('메모리 용량',H,434,1),('블록과 스레드의 병렬성',P,434,1),('메모리 접근 패턴',B,434,1),('연산 공간의 분할',Y,438,1))
  return
 for l,(x,n,d,c,label) in enumerate(levels):
  u=f(398+1.8*l,399.3+1.8*l)
  if not u:continue
  txt(label,x,216,39,c,o=u)
  for z in range(2):
   mat=Matrix(x,414+266*z,d,[A,B][z],n)
   size=[8,4,2][l]
   def select(i,j):
    if t<404+l*2:return False
    if t>=418 and l==2:return (j if z==0 else i)==int((t-418)*1.4)%4 and Y
    return i<size and j<size
   mat.draw(select,.48*u)
  if l:
   x1=levels[l-1][0]+147;x2=x-146
   for z in range(2):
    y=414+z*266;line((x1,y),(x2,y),G,4)
    if t>=402+2*l:
     for r in range(4):
      p=((t*.64+r*.25)%1);dot(mix(x1,x2,p),y,9,H)
   if t>=410+8*(l-1):
    txt('스레드 블록' if l==1 else '스레드 하나',x,855,34,W)
    for i in range(4 if l==1 else 2):
     for j in range(4 if l==1 else 2):
      xx=x+32*(j-(1.5 if l==1 else .5));yy=899+i*24
      rect(xx-12,yy,24,19,C,.5+.5*math.sin(t*3+i+j)**2)
 if t<410:txt('계층마다 더 작은 타일로 분할' if t>=404 else '용량 감소   →   접근 속도 증가',960,919,37,D)
 if t>=410:txt('입력 타일' if t<426 else '반복되는 재사용',273,866,35,H)
def ending():
 if t<449:
  u=f(442,446);sp=Space(550,514,45,.78,gap=40*(1-u));sp.grid()
  for l,c in enumerate([A,B,C]):
   Matrix(1200+l*247,516,23,c,8,18*f(445,449)).draw(alpha=.82)
   mathtext('ABC'[l],1200+l*247,332,44,c)
  txt('하나의 행렬 곱셈',1447,764,45,W)
 else:
  u=f(449,454);sp=Space(555,557,29,.78+.11*math.sin(t*.43))
  for l in range(3):
   if u:sp.project(points(8),l,u)
  sp.grid(8,lambda i,j,k:Y if t>458 and i==7 and k==7 and j<=7*f(458,463) else P)
  if t<458:side('연산 공간',('부피   ·   곱셈 수',P,450,1),('정사영   ·   원소 수',H,454,1))
  elif t<465:side('데이터 재사용',('2N³  →  2N³ / T',H,458),('Q = Ω(N³ / √S)',Y,461))
  else:
   txt('행렬 곱셈과 타일링',1462,246,49)
   txt('스칼라 곱셈 수',1462,399,34,D);mathtext('N³',1462,500,72,P)
   txt('데이터 이동량',1462,650,34,D,o=f(469,471))
   mathtext('Θ(N³ / √S + N²)',1462,751,64,H,f(470,473))
   txt('고전적 행렬 곱셈  ·  2계층 메모리',1462,893,31,Y,o=f(475,478))
  rect(0,0,1920,1080,BG,f(481.25,482))
if __name__=='__main__':
 for i in map(int,sys.argv[1:] or range(9)):export(i)
