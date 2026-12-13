"""Persistent world coordinates and orthographic camera. Manim draws the vector assets."""
import sys,os,json,subprocess,bisect,textwrap,math
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
from manim import *
D=Path(__file__).resolve().parent
root=D.parents[1];sys.path.insert(0,str(root))
from episodes.tensor01_triangle.scene import cell,t,pt,B,M,G,V,W,S,NAVY
from manim.camera.camera import Camera
config.frame_width=9;config.frame_height=16
caps=json.loads((D/'timing.json').read_text('utf8'))['captions']
bg='#09121E'
abc=[B,M,V];edgecolors=[M,V,B]
# A key identifies a mathematical object across shots.
keys=[];objects={};links={};view=(0,1,1)
def key(sec,dur=1):
 global objects,links
 keys.append((sec,dur,objects.copy(),links.copy(),view))
def put(k,s,x,y,c=W,z=36,w=7,box=0,h=.94):
 objects[k]=(x,y,(s,c,z,w,box,h))
def wire(k,a,b,c=S,dash=False):links[k]=(a,b,c,dash)
def keep(*prefix):
 for k in list(objects):
  if not k.startswith(prefix):del objects[k]
 for k,(a,b,*_) in list(links.items()):
  if a not in objects or b not in objects:del links[k]
def title(s):put('title',s,0,6.16,W,34)
def note(s,c=G,y=-3.22):put('note',s,0,y,c,42)
title('랭크로 거리를 잴 수 있을까?')
def dots(d=2.6,y=2):
 for j in range(2):put('p'+str(j),'AB'[j],(2*j-1)*d/2,y,B,32,.7,1,.65)
 wire('ab','p0','p1',B)
dots();note('거리 d  ↔  행렬 랭크',y=-2.9);key(0,0)
view=(0,1.3,1.08);key(5,1.8)
for j in range(2):put('p'+str(j),'0',(-1+2*j)*1.3,2,B,33,.7,1,.65)
note('공유 가능한 값   0, 1',y=-2.9);key(11)
for j in range(2):put('p'+str(j),'1',(-1+2*j)*1.3,2,B,33,.7,1,.65)
key(15)
def matrix(col=False):
 for j,s in enumerate('1001'):
  x=(j%2-.5)*.92 if not col else 0
  y=3.95-j*.83 if col else 4.05-(j//2)*.91
  put('a'+str(j),s,x,y,B if s=='1' else S,32,.78,1,.72)
view=(0,1,1);dots(4,-.32);matrix();title('같은 값일 때만 1');note('Tᵢⱼ = 1   ⇔   i = j');key(17,1.35)
def cut(x,y=1,theta=0,l=7.25):
 dx=math.sin(theta)*l/2;dy=math.cos(theta)*l/2
 for j,u in enumerate([-1,1]):put('c'+str(j),'·',x+u*dx,y+u*dy,S,17)
 wire('cut','c0','c1',S,True)
title('분할선으로 인덱스를 묶기');cut(0,.25,l=3.55);note('왼쪽  i    |    오른쪽  j');key(23)
put('rank','rank = 2',0,-1.82,G,40);key(27)
cut(2.83,.25,l=3.55);note('왼쪽  (i, j)    |    오른쪽  ∅');key(34,1.5)
matrix(True);put('rank','rank = 1',0,-1.82,G,40);key(38,1.5)
title('로그 랭크는 분리를 표시한다');put('rank','log₂ 1 = 0',0,-1.82,G,42);key(44)
cut(0,.25,l=3.55);matrix();put('rank','log₂ 2 = 1',0,-1.82,G,42);note('서로 다른 영역');key(47,1.25)
keep('title','p','c');title('분리하는 직선의 위치 범위')
def sweep(sec,d,x):
 dots(d,2.38);cut(x,1.2,l=6.3)
 for j,u in enumerate([-1,1]):put('lim'+str(j),'◆',u*d/2,-.3,G,22)
 wire('range','lim0','lim1',G)
 put('status',f'log₂ rank = {int(abs(x)<d/2)}',0,-1.52,G,40)
 note('금색 구간 안에서만 두 점이 분리된다',W);key(sec,.48)
for sec,d,x in [(51,2.6,-3.1),(52,2.6,-1.1),(53,2.6,.5),(54,2.6,2.85),(55,4.6,2.85),(56,4.6,1.8),(57,4.6,-.8)]:sweep(sec,d,x)
keep('title','p','c');title('방향을 바꾸면 투영 폭도 바뀐다')
for j in range(33):
 theta=j*math.pi/32
 cut(.0,2.38,theta,l=5.9)
 nx,ny=math.cos(theta),-math.sin(theta)
 for k,u in enumerate([-1,1]):
  mag=u*2.3*nx
  put('lim'+str(k),'◆',mag*nx,2.38+mag*ny,G,24)
  wire('projection'+str(k),'p'+str(k),'lim'+str(k),S,True)
 wire('range','lim0','lim1',G)
 put('status',f'투영 폭   {4.6*abs(nx):.2f}',0,-1.56,G,40)
 note('거리  =  (π / 2) × 평균 투영 폭',W)
 key(58+j*.22,.22)
keep('title','p');title('로그의 평균에서 기하평균으로')
put('f','(log₂ r₁ + log₂ r₂) / 2',0,.15,B,40);note('두 분할에 같은 가중치를 주면',W)
key(66)
put('f','2^[(log₂ r₁ + log₂ r₂) / 2]',0,.15,B,38)
put('ans','√(r₁ r₂)',0,-1.43,G,47);key(69)
title('기하평균은 직합에서 어떻게 될까?');key(72)
def squares(cutmode=0):
 for g,x in [('U',-1.97),('V',1.97)]:
  for j,(a,b) in enumerate([(-1,1),(1,1),(1,-1),(-1,-1)]):
   put(g+str(j),'●',x+a*.94,2.84+b*.94,B if g=='U' else M,22)
  for j in range(4):wire(g+str(j),g+str(j),g+str((j+1)%4),S,True)
  wire(g+'shared',g+'0',g+('1' if g=='U' else '3'),B if g=='U' else M)
  put(g+'name',g,x,4.38,B if g=='U' else M,32)
  if cutmode:
   for j,u in enumerate([-1,1]):put(g+'c'+str(j),'·',x+u*1.26*(cutmode==2),2.84+u*1.26*(cutmode==1),S,17)
   wire(g+'cut',g+'c0',g+'c1',G,True)
keep('title');title('두 가지 비트 공유 구조');squares();key(76,1.35)
squares(1);put('ur','2',-1.97,1.22,B,44);put('vr','1',1.97,1.22,M,44);note('수직 분할');key(82)
squares(2);put('ur','1',-1.97,1.22,B,44);put('vr','2',1.97,1.22,M,44);note('수평 분할');key(86,1.35)
put('ur','(2, 1)',-1.97,1.22,B,40);put('vr','(1, 2)',1.97,1.22,M,40);key(89)
for g,x,c in [('u',-1.97,B),('v',1.97,M)]:put(g+'val','√2',x,-.12,c,44)
note('각각 기하평균');key(91)
keep('title','ur','vr','uval','vval');title('직합에서는 서로 다른 블록')
for j in range(4):
 for k in range(4):
  s='U' if j<2 and k<2 else 'V' if j>=2 and k>=2 else '0'
  put('m'+str(j*4+k),s if s=='0' else '',(k-1.5)*.79,3.04+(1.5-j)*.76,{'U':B,'V':M,'0':S}[s],27,.72,1,.7)
put('blocku','U',-.8,3.8,B,40);put('blockv','V',.8,2.27,M,40)
note('각 분할에서 랭크가 더해진다',W);key(94,1.25)
put('f','수직  2 + 1 = 3',0,-.95,G,35);key(99)
put('f','수평  1 + 2 = 3',0,-.95,G,35);key(101.5)
put('f','√(3 × 3)  =  3',0,-1.56,G,44);note('먼저 직합하고 평가');key(104)
keep('title','uval','vval','f');title('평가와 직합의 순서를 바꾸면')
put('f','3',-1.95,2.8,G,61);put('uval','√2',1.2,2.8,B,41);put('vval','√2',2.74,2.8,M,41);put('plus','+',1.97,2.8,W,35)
put('l','직합 → 평가',-1.95,4,S,26);put('r','평가 → 더하기',1.97,4,S,26);key(108,1.45)
put('uval','2√2',1.97,2.8,M,61);objects.pop('vval');objects.pop('plus');key(111)
put('neq','≠',0,2.8,'#F29494',62);note('직합에 대한 가법성이 깨진다','#F29494',-.27);key(114)
put('req','F(U ⊕ V) = F(U) + F(V)',0,-2.02,W,37);key(118)
note('기하평균의 직합 반례','#F29494',-.27);key(122,1.5)
keep('title','req');title('거리와 대수 규칙을 함께 만족할까?')
dots(4,3);put('dist','두 점 사이의 거리 d',0,1.94,B,34);note('두 조건을 만족하는 가격 체계?');key(128,1.4)
put('ex','존재 정리',0,-3.22,G,49);objects.pop('note');key(136,1.2)
title('유클리드 가격 체계');key(139)
title('한 비트 공유 비용과 평균 폭');put('p2','C',0,4.75,M,31,.7,1,.65)
wire('ac','p0','p2',B);wire('bc','p1','p2',B)
put('dist','공유 비용 = 정규화된 평균 폭',0,.25,G,35)
put('req','유클리드 차트에서 대각 가격의 공동 볼록성 조건',0,-1.21,S,23);key(145.8,1.7)
for j in range(19):
 theta=j*math.pi/18;nx,ny=math.cos(theta),math.sin(theta)
 pts=[(-2,3),(2,3),(0,4.75)]
 z=[(x*nx+(y-3.65)*ny) for x,y in pts]
 for k,s in enumerate(z):
  put('proj'+str(k),'●',s*nx,3.65+s*ny,G,21)
  wire('projection'+str(k),'p'+str(k),'proj'+str(k),S,True)
 wire('width','proj'+str(z.index(min(z))),'proj'+str(z.index(max(z))),G)
 key(148+j*.31,.31)
title('기하학과 텐서 대수의 연결');put('ex','거리  ·  평균 폭  ·  직합',0,-3.22,G,36);key(154,1.3)


# Manim Cairo sprites are rasterized once at oversampled resolution.
from functools import lru_cache
config.pixel_width=1440;config.pixel_height=2560
cam=Camera(background_opacity=0)
@lru_cache(None)
def sprite(spec):
 s,c,z,w,box,h=spec
 if box:
  o=cell(s,0,0,c,w,h)
  o[1].scale(min(1,z/32))
 elif '\n' in s:o=VGroup(*[t(l,0,0,c,z,w) for l in s.split('\n')]).arrange(DOWN,buff=.16)
 else:o=t(s,0,0,c,z,w)
 cam.reset();cam.capture_mobjects([o])
 img=cam.get_image().convert('RGBA');return img.crop(img.getchannel('A').getbbox())
@lru_cache(1000)
def sized(spec,w):
 a=sprite(spec);return a.resize((w,max(1,round(a.height*w/a.width))),Image.Resampling.LANCZOS)
starts=[round(k[0]*30) for k in keys]
def frame(f,res):
 idx=bisect.bisect_right(starts,f)-1
 sec,d,new,edges,v=keys[idx];_,_,old,oldedges,u=keys[max(idx-1,0)]
 q=min(1,(f-starts[idx]+1)/(30*d)) if d else 1
 q=q*q*(3-2*q)
 if q==1:old=new;oldedges=edges
 x0,y0,z=[a+(b-a)*q for a,b in zip(u,v)]
 scale=res/9
 im=Image.new('RGB',(res,round(16*scale)),bg);draw=ImageDraw.Draw(im)
 pos={};layers=[]
 for k in dict.fromkeys([*old,*new]):
  a=old.get(k,new.get(k));b=new.get(k,a)
  x=a[0]+(b[0]-a[0])*q;y=a[1]+(b[1]-a[1])*q
  if k!='title':x=(x-x0)*z;y=(y-y0)*z+1
  if sec==143 and k in ('ts','us'):y+=(1 if k=='ts' else -1)*1.34*math.sin(math.pi*q)
  x-=.2;pos[k]=(x,y)
  gain=q if k not in old else 1-q if k not in new else 1
  spec=a[2] if q<.5 else b[2]
  if k=='status' and 51<=f/30<58:
   cut_x=old['c0'][0]+(new['c0'][0]-old['c0'][0])*q if 'c0' in old else new['c0'][0]
   half=(old['p1'][0]+(new['p1'][0]-old['p1'][0])*q)
   spec=('log₂ rank = '+str(int(abs(cut_x)<half)),*spec[1:])


  if a[2]!=b[2] and a[2][0]!=b[2][0]:gain*=1-.17*math.sin(math.pi*q)
  layers.append((x,y,spec,gain*(z if k!='title' else 1)))
 def pix(x,y):return round((4.5+x)*scale),round((8-y)*scale)
 for k in dict.fromkeys([*oldedges,*edges]):
  a,b,c,dash=edges.get(k,oldedges.get(k))
  x,y=pos[a];dx,dy=pos[b][0]-x,pos[b][1]-y
  gain=q if k not in oldedges else 1-q if k not in edges else 1

  n=18 if dash else 1
  for j in range(n):
   start=j/n;end=min(gain,(j+(.58 if dash else 1))/n)
   if start<end:draw.line([pix(x+dx*start,y+dy*start),pix(x+dx*end,y+dy*end)],c,max(1,round(scale*.046)))
 a,b,s=caps[bisect.bisect_right(capstarts,f)-1]
 layers.append((-.34,-5.71,('\n'.join(textwrap.wrap(s,17,break_long_words=False)),W,28,7.05,0,0),1))
 for j,(x,y,spec,gain) in enumerate(layers):
  w=round(sprite(spec).width*gain*scale/160)
  if w<2:continue
  img=sized(spec,w);px,py=pix(x,y);left=px-w//2;top=py-img.height//2
  assert left>=0 and left+w<=res and top>=0 and top+img.height<scale*(14.98 if j==len(layers)-1 else 12.42),(f,spec,left,top,img.size)
  im.paste(img,(left,top),img)
 draw.line([pix(-3.9,5.79),pix(3.5,5.79)],NAVY,max(1,res//350))
 draw.line([pix(-3.9,5.79),pix(-3.9+7.4*f/4740,5.79)],G,max(1,res//350))
 return im
capstarts=[c[0] for c in caps]


