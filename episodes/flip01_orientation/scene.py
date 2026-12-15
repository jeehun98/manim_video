from pathlib import Path
import sys,json,math,textwrap,bisect
import numpy as np
from PIL import Image,ImageDraw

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

 t=sec
 E=ease
 pi=math.pi
 def unit(a):return np.exp(1j*a)
 def pt(z):return z.real,z.imag
 def path(z,c,w=.05):
  pts=[xy(pt(q)) for q in z]
  if len(pts)>1:draw.line(pts,c,max(1,round(sc*w)),joint='curve')
 def mark(z,c=G,r=.093):dot(pt(z),c,r)
 def arc(o,r,a=0,h=2*pi,c=B,w=.05):
  path(o+r*unit(np.linspace(a,a+h,2+int(abs(h)*52))),c,w)
 def num(s,x,y,c=G):
  for i,ch in enumerate(s):txt(ch,y+(-.16 if ch=="." else .17 if ch=="°" else 0),c,32,x+.265*(i-(len(s)-1)/2))
 R='#FF817B';grid='#253D53'
 def arr(p,q,c,w=.072):
  if abs(q-p)<.06:mark(p,c);return
  u=(q-p)/abs(q-p)*min(.21,.36*abs(q-p))
  path([p,q],c,w);path([q-u*(1+.54j),q,q-u*(1-.54j)],c,w)
 def label(z,s,c=W,size=28):txt(s,z.imag,c,size,z.real)
 def matrix(y,entries,x=.53):
  for i,d in enumerate([-1,1]):
   a=x+1.95*d
   path([a-.2*d+(y+.75)*1j,a+(y+.75)*1j,a+(y-.75)*1j,a-.2*d+(y-.75)*1j],S)
   for j in [0,1]:
    s=entries[2*j+i]
    if s:txt(s,y+.36-.72*j,[B,G][i],27,x+d*.91)
  txt('A =',y,W,30,x-2.65)
 def axis(o,h):
  path([o-h,o+h],grid,.045);path([o-h*1j,o+h*1j],grid,.045)
 def sign(d):return R if abs(d)<1e-8 else M if d>0 else V
 title=state([(0,'방향을 뒤집는 순간'),(7,'왜 한 차원이 사라질까?'),(15,'세로축만 줄이면'),(24,'압축에서 반전까지'),(32,'넓이에 부호를 붙이면'),(48,'다른 경로로 돌아간다면?'),(60,'행렬식은 연속이다'),(65,'중간값 정리'),(73,'두 벡터가 한 직선 위에'),(80,'유한 차원에서도'),(84,'행렬을 점으로 본다면?'),(98,'행렬이 그리는 경로'),(105,'특이행렬을 제거하면'),(112,'경로로 연결되는가?'),(119,'복소수라면 어떨까?'),(129,'원을 따라 0을 우회하기'),(139,'유니터리 변환'),(149,'같은 두 끝점, 다른 경로')])
 txt(title,6.3,W,36);line((-3.7,5.7),(3.7,5.7),grid)
 line((-3.7,5.7),(-3.7+7.4*t/162,5.7),G)
 _,_,s=caps[bisect.bisect_right(capstarts,f)-1]
 txt('\n'.join(textwrap.wrap(s,16,break_long_words=False)),-5.86,W,29,-.12)
 if t<84:
  u=.5*(E(.8,2.1)+E(4.2,2.3))-E(7,2)
  if t>=9:u=.34*(E(15,4)-E(22,2))+.5*(E(24,3.4)+E(29,2.6))
  if t>=32:u=1-E(32,3)+E(35,7)-E(42,1.5)+.5*(E(43.5,1.6)+E(46,1.7))
  if t>=48:u=1-E(49,5)+E(55,9)-E(65,2)+.5*E(68,4)
  d=1-2*u
  ang=.67*E(54,2.5)+.39*math.sin(2*pi*u)*E(55,1)
  shear=.62*E(56,2)
  a=unit(ang);b=a*(shear+1j*d)
  assert abs((a.conjugate()*b).imag-d)<1e-8
  scale=2.25-.55*E(48,5)
  o=2.15j-scale*(a+b)/2
  for j in range(-4,5):
   for z in (1,1j):
    q=2.15j+z*j*.72
    path([q-2.88j*z,q+2.88j*z],NAVY,.023)
  axis(o,1.36)
  p=o+scale*a;q=o+scale*b;r=p+q-o
  c=sign(d)
  if not 9<=t<12:
   k=E(12,2) if t>=12 else 1
   poly=[o,p,p+(q-o)*k,o+(q-o)*k,o]
   draw.polygon([xy(pt(z)) for z in poly],fill=('#143D40' if d>0 else '#312947'))
   path(poly,c,.045)
   for j in [.25,.5,.75]:
    path([o+j*(p-o),o+j*(p-o)+k*(q-o)],c,.018)
    path([o+k*j*(q-o),p+k*j*(q-o)],c,.018)
  if abs(d)<1e-8:path([2.15j-3.42*a,2.15j+3.42*a],R,.065)
  arr(o,p,B);arr(o,q,G);mark(o,W,.074)
  if 9<=t<15:
   label(p+.33,'e₁',B);label(q+.33j,'e₂',G)
  if t<9:
   txt('평면   →   직선   →   평면',-1.82,W,31)
   txt('차원   2 → 1' if abs(d)<1e-8 else ('방향 보존' if d>0 else '방향 반전'),-3.2,c,38)
  elif t<19:
   txt('가로 길이  1',-1.58,B)
   txt('세로 길이',-2.75,G,30,-1.38);num(f'{abs(d):.2f}',1.03,-2.75)
  elif t<32:
   matrix(-1.92,['1','0','0','1 − 2t' if t>=21 else ''])
   txt('t =',-3.42,S,28,-1.96);num(f'{u:.2f}',-.91,-3.42)
   txt('세로 계수',-3.42,G,23,.65);num(f'{d:+.2f}',2.36,-3.42)
  elif t<48:
   txt('det A = 1 − 2t',-1.47,W,35)
   txt('넓이 비',-2.58,S,27,-1.99);num(f'{abs(d):.2f}',-1.99,-3.46)
   txt('행렬식',-2.58,S,27,1.73);num(f'{d:+.2f}',1.73,-3.46,c)
   if t>=39:txt('반전' if d<0 else '보존' if d>0 else '붕괴',4.8,c,24)
  elif t<65:
   txt('회전과 전단을 더해도' if t>=55 else '대각행렬에서만 일어날까?',-1.57)
   txt('A = R(θ) · D(t) · H(k)' if t<60 else 'det A = ad − bc',-2.57,G,31)
   txt('det A =',-3.63,W,29,-1);num(f'{d:+.2f}',1.12,-3.63,c)
  elif t<73:
   y=-2.62
   line((-3.22,y),(3.22,y),S)
   path([-2.66+(y+.95)*1j,2.66+(y-.95)*1j],B)
   mark(-2.66+5.32*u+(y+.95*d)*1j,c,.136)
   txt('+1',y+.98,M,24,-3.17);txt('−1',y-.95,V,24,3.18)
   txt('0',y-.45,R,26)
   txt('det A(t)',y+1.01,W,26,1.28)
  else:
   txt('두 번째 열 = 0.62 × 첫 번째 열' if t<80 else '실수 n × n 행렬',-1.56,G,30)
   txt('det A = 0',-2.57,R)
   txt('rank A = 1' if t<80 else 'rank A < n',-3.57,W)
 elif t<119:
  if t<98:
   matrix(3.35,['a','b','c','d'])
   for j,s in enumerate('abcd'):
    h=E(90+j*.73,1.9)
    if h:
     x=.53+(.91 if j%2 else -.91);y=3.71-.72*(j//2)
     txt(s,y+(.78-y)*h,[B,G][j%2],27,x+((j-1.5)*1.12-x)*h)
   if t>=94:
    txt('(',.78,W,32,-2.19);txt(')',.78,W,32,2.19)
   mark(-1.32j,M,.13)
   txt('행렬 한 개  ↔  점 한 개' if t<94 else '실수 좌표 4개  ·  4차원',-2.76)
  else:
   txt('4차원 공간의 단면    a = 1,  c = b',5.02,S,23)
   o=1.76j;axis(o,2.65)
   def loc(x,y):return o+2.1*x+1.52j*y
   def curve(x):return loc(x,x*x)
   z=np.linspace(-1.14,1.14,146)
   edge=[curve(i) for i in z]
   draw.polygon([xy(pt(q)) for q in edge+[loc(1.14,1.62),loc(-1.14,1.62)]],fill='#153C40')
   draw.polygon([xy(pt(q)) for q in edge+[loc(1.14,-1.3),loc(-1.14,-1.3)]],fill='#28233E')
   path(edge,R if t<106 else bg,.07+.14*E(105,2))
   label(loc(0,1.35),'det > 0',M);label(loc(.56,-.85),'det < 0',V)
   label(o+2.88,'b',B);label(o+2.75j,'d',G,22)
   u=E(98,6)
   def trace(k):return loc(.62*math.sin(pi*k),1-2*k+.62**2*math.sin(pi*k)**2)
   for j in np.linspace(0,u,120):
    if t<106 or abs(j-.5)>.065:mark(trace(j),W,.035)
   mark(trace(0),M,.116);mark(trace(u),V if u>.5 else M,.116)
   if t>=112:
    mark(trace(.435*E(112,3)),G,.12);mark(trace(1-.435*E(112,3)),G,.12)
   if t>=101:mark(trace(.5),R if t<106 else bg,.13)
   txt('det A = d − b²',-1.42,W,33)
   txt('제거할 경계    d = b²' if t<108 else ('실수 가역행렬 전체' if t<112 else '서로 다른 부호 사이에는 경로가 없다'),-2.55,R if t<108 else S,29)
   txt(('두 개의 경로 연결 성분' if t<115 else '위상수학  ·  경로 연결성') if t>=108 else '한 경로가 경계를 지난다',-3.57,G,30)
 else:
  txt('실수축',5.05,B,28)
  y=3.92j
  path([y-3.08,y+3.08],S)
  k=E(124,4.3)-E(146,3)+E(149,5)
  arr(y+2.27,y+2.27*(1-2*k),B)
  for j in [-1,0,1]:
   mark(y+j*2.27,R if j==0 else B,.126)
   label(y+j*2.27-.48j,['−1','0','1'][j+1],R if not j else W,24)
  if k>=.5:txt('0 통과',4.88,R,23,2.28)
  txt('복소평면',2.45,M,28)
  o=.27j;rad=1.76
  path([o-2.7,o+2.7],S);path([o-1.52j,o+1.97j],grid)
  for i in range(20):arc(o,rad,pi+i*pi/20,.073,grid,.029)
  arc(o,rad,0,pi,grid)
  u=E(129,4.5)-E(134,4.6)+E(139,5)-E(146,3)+E(152,6)
  z=unit(pi*u);q=o+rad*z
  arc(o,rad,0,pi*u,M,.074)
  arr(o,q,G,.048);mark(q,M,.124);mark(o,R,.105)
  for j in [-1,0,1]:label(o+rad*j-.37j,['−1','0','1'][j+1],W,22)
  if t>=133.4 and not 149<=t<157:txt('0 우회',2.45,M,23,2.49)
  txt(state([(119,'A = diag(1, z)'),(129,'z = cos θ + i sin θ'),(134,'|z| = 1'),(139,'U = diag(1, z)     |z| = 1'),(149,'실수  ·  행렬식은 0을 통과'),(156,'복소수  ·  단위원 위의 경로')]),-2.15,W,29)
  txt(state([(119,'z :  1 → −1'),(129,'0 ≤ θ ≤ π'),(134,'‖Av‖ = ‖v‖'),(139,'U†U = I'),(144,'ψ(t) = U(t) ψ(0)'),(149,'중간값 정리'),(154,'경로 연결성'),(157,'길이를 지키는 유니터리 변환')]),-3.45,G,32)
 return im

