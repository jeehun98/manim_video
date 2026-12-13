from pathlib import Path
import sys,json,math,textwrap,bisect
import numpy as np
from PIL import Image,ImageDraw
from scipy.spatial import ConvexHull
D=Path(__file__).resolve().parent
root=D.parents[1]
sys.path.insert(0,str(root))
from episodes.tensor02_rank.scene import sprite,sized,B,M,V,W,G,S,NAVY,bg
caps=json.loads((D/'timing.json').read_text('utf8'))['captions']
capstarts=[a for a,b,s in caps]
def frame(f,res):
 sec=f/30
 sc=res/9
 im=Image.new('RGB',(res,round(16*sc)),bg)
 draw=ImageDraw.Draw(im)
 def xy(p):return round((4.3+p[0])*sc),round((8-p[1])*sc)
 def line(a,b,c,w=.04):
  draw.line([xy(a),xy(b)],fill=c,width=max(1,round(sc*w)))
 def dot(p,c,r=.105):
  x,y=xy(p);r*=sc
  draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
 def txt(s,y,c=W,z=34,x=0):
  if s.startswith('θ =') or s.startswith('W = 1.'):
   for i,ch in enumerate(s):
    if ch!=' ':txt(ch,y,c,z,(i-(len(s)-1)/2)*.295)
   return
  spec=(s,c,z,7.08,0,0)
  img=sized(spec,round(sprite(spec).width*sc/160))
  a,b=xy((x,y));a-=img.width//2;b-=img.height//2
  assert a>=0 and a+img.width<=res and b>=0 and b+img.height<sc*(15.1 if y<-5 else 12.45),(sec,s)
  im.paste(img,(a,b),img)
 def ease(start,dur):
  u=min(1,max(0,(sec-start)/dur));return u*u*(3-2*u)
 def state(seq):return next(v for a,v in reversed(seq) if sec>=a)
 title=state([(0,'두 점 사이의 거리를 넘어'),(8,'직선 위에 내린 그림자'),(27,'모든 방향에서 측정한 길이'),(42,'평균에서 거리 복원하기'),(49,'세 점의 폭'),(63,'세 변은 폭을 몇 번 덮을까?'),(82,'정규화된 평균 폭'),(99,'점을 더하면 폭도 커질까?'),(118,'점들을 감싸는 볼록껍질'),(135,'텐서 기하학과 정보 공유'),(159,'거리에서 공유 비용까지')])
 txt(title,6.34,W,34)
 line((-3.7,5.77),(3.7,5.77),NAVY)
 line((-3.7,5.77),(-3.7+7.4*sec/168,5.77),G)
 a,b,s=caps[bisect.bisect_right(capstarts,f)-1]
 txt('\n'.join(textwrap.wrap(s,17,break_long_words=False)),-5.7,W,28,-.13)
 grow=ease(3,1.6)-ease(7,1.8)+ease(49,2.7)-ease(139,3)+ease(147,2.2)
 scale=2.75-.33*grow
 base=2.18-1.7*grow
 p=[(-scale,base),(scale,base)]
 if grow>0:p.append((.69*(1-ease(90,4)),base+grow*scale*(1.44+.2920508076*ease(90,4))))
 pts=np.array(p)
 if 99<=sec<140 or sec>=153:
  for k,(x,y) in enumerate([(0,1.85),(-.84,1.12),(.65,2.04),(-.36,2.73),(.96,1.15),(.09,3.45),(.1,1.04)]):
   if sec>=(99 if sec<140 else 153)+k*.51:p.append((x,y))
 if 112<=sec<139:
  for start,x,y in [(112,3.02,3.51),(118,-2.94,3.2),(120,-1.73,4.42),(122,.72,-.23)]:
   if sec>=start:p.append((x*ease(start,2),2+(y-2)*ease(start,2)))
 pts=np.array(p)
 ids=ConvexHull(pts).vertices if len(p)>2 else [0,1]
 hull=pts[ids]
 P=sum(np.linalg.norm(hull[j]-q) for j,q in enumerate(np.roll(hull,-1,axis=0)))/4.84
 angle=math.pi*(.32*ease(15,3.5)-.32*ease(19,2)+.5*ease(22,3.4)+1.5*ease(27,10)+ease(37,6)+.95*ease(75,7)+.05*ease(82,2)+ease(102,6)+ease(112,6)+ease(122,9))
 u=np.array([math.cos(angle),math.sin(angle)])
 center=np.array([0.,2.18-1.06*(ease(12,1.2)-ease(14,1)) - 2.35*(ease(49,2)-ease(74,1))])
 h=(pts-center)@u
 proj=center+h[:,None]*u
 width=np.ptp(h)
 if 12<=sec<135:
  line(center-3.33*u,center+3.33*u,S,.018)
  for q,r in zip(pts,proj):
   for j in range(0,18,2):line(q+(r-q)*j/18,q+(r-q)*(j+1)/18,'#63839B',.019)
 for j,k in enumerate(ids):
  l=ids[(j+1)%len(ids)]
  line(p[k],p[l],[B,M,V][j] if len(p)==3 else B,.055)
 for k,q in enumerate(p):
  dot(q,B if k in ids else M,.13 if k in ids else .084)
 if 12<=sec<135:
  line(proj[h.argmin()],proj[h.argmax()],G,.084)
  for q in proj:dot(q,G,.083)
 if sec<12:
  txt('세 점의 거리는?' if 3<=sec<8 else 'd = |AB|',-1.75,G,49)
 elif sec<49:
  txt(f'θ = {round(math.degrees(angle))%180}°      투영 길이  {width/5.5:.2f} d',-1.87,G,32)
  txt(state([(0,'두 점을 직선에 정사영'),(19,'평행할 때  d'),(22,'수직일 때  0'),(27,'w(θ) = d |cos θ|'),(37,'평균  |cos θ|  =  2 / π'),(42,'(π / 2) × (2d / π) = d')]),-3.38,W,36)
 elif sec<63:
  txt('왼쪽 끝에서 오른쪽 끝까지',-1.77,W)
  txt('폭  =  최댓값 − 최솟값',-3.22,G,38)
 elif sec<87:
  spans=sorted([(abs(h[j]-h[(j+1)%3]),j) for j in range(3)],reverse=True)
  for i,(length,j) in enumerate(spans):
   if sec<[63,72,73][i]:continue
   a0,a1=sorted([h[j],h[(j+1)%3]])
   y=-1.68 if i==0 else -2.25
   line((a0,y),(a0+(a1-a0)*ease([63,72,73][i],.85),y),[B,M,V][j],.19)
  txt(state([(63,'가장 긴 정사영'),(67,'바깥 두 점 사이의 폭  w'),(72,'나머지 두 변도 합하면  w'),(75,'세 변의 투영 길이 합  =  2w'),(82,'평균을 내고  π / 2 를 곱하면')]),-3.52,G,32)
 else:
  if sec>=135:
   for q in pts:
    dot(q,NAVY,.245);txt('1',q[1],G,25,q[0])
   txt('대각 가격의 공동 볼록성 가정',-3.58,S,24)
  txt(state([(87,'2W = a + b + c'),(90,'W = (a + b + c) / 2'),(94,'W = (1 + 1 + 1) / 2'),(99,'내부점은 폭을 바꾸지 않는다'),(112,'새로운 경계가 생기면 폭이 증가'),(118,'W = 볼록껍질의 둘레 / 2'),(135,'정규화된 평균 폭과 공유 비용'),(141,'두 점에서 한 비트 공유'),(147,'세 점에서 한 비트 공유'),(153,'내부점도 같은 비트를 공유'),(159,'거리 → 평균 폭 → 공유 비용')]),-1.31,W,33)
  txt(f'W = {P/2:.2f}' if sec<135 else ('H = d' if 141<=sec<147 else 'H = W = 1.5' if sec>=149.2 else 'H = W'),-2.59,G,45)
 return im

