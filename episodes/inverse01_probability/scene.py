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
 title=state([(0,'역행렬로 되돌릴 수 있다?'),(6,'확률이라면 어떨까?'),(14,'두 상태의 확률'),(23,'확률분포는 선분 위의 점'),(28,'75% 유지, 25% 전환'),(36,'첫 번째 상태에서 출발'),(43,'두 번째 상태에서 출발'),(50,'어디까지 도달할까?'),(57,'선분의 가운데 절반'),(62,'역행렬은 존재한다'),(67,'실제 출력에서 출발'),(75,'같은 역행렬, 다른 입력'),(84,'합은 1인데 왜 안 될까?'),(90,'압축해도 구별되는 점들'),(97,'실제 출력은 복원된다'),(103,'도달할 수 없는 분포'),(112,'두 가지 가역성'),(120,'양방향 모두 가능하려면?'),(127,'끝점은 끝점으로'),(132,'유지하거나 교환하거나'),(138,'꼭짓점의 순열'),(147,'연속적으로 바꾸려면?'),(155,'확률에서 진폭으로'),(162,'길이를 보존하는 회전'),(168,'공간이 정하는 가역성')])
 txt(title,6.28,W,36)
 line((-3.65,5.66),(3.65,5.66),grid)
 line((-3.65,5.66),(-3.65+7.3*t/175,5.66),G)
 _,_,s=caps[bisect.bisect_right(capstarts,f)-1]
 rows=textwrap.wrap(s,16,break_long_words=False)
 if len(rows)>2:
  j=min((i for i,c in enumerate(s) if c==' '),key=lambda i:abs(i-len(s)/2))
  rows=[s[:j],s[j+1:]]
 txt('\n'.join(rows),-5.88,W,29,-.13)
 def mat(y,kind='T'):
  inverse=kind=='T⁻¹'
  data={'T':['0.75','0.25','0.25','0.75'],'T⁻¹':['1.5','−0.5','−0.5','1.5'],'I':['1','0','0','1'],'X':['0','1','1','0']}[kind]
  txt(kind+' =',y,W,32,-2.35)
  for j in range(2):
   d=2*j-1;x=.62+d*2
   path([x-.22*d+(y+.86)*1j,x+(y+.86)*1j,x+(y-.86)*1j,x-.22*d+(y-.86)*1j],S)
   for i in range(2):
    if 28<=t<32 and i!=j:continue
    c=R if inverse and i!=j else (B,G)[i]
    if 36<=t<50 and j!=int(t>=43):c=S
    txt(data[j+2*i],y+.41-.82*i,c,33,.62+d*.94)
 def mix(a,b,h):return a+(b-a)*h
 def rail(y,cut=False,w=5.7,x=0,labels=True):
  def p(v):return x+w*(v-.5)+y*1j
  path([p(0),p(1)],grid,.095)
  if cut:path([p(.25),p(.75)],M,.105)
  for k in ([0,.25,.75,1] if cut else [0,1]):
   z=p(k);c=M if 0<k<1 else S
   mark(z,c,.079)
   if labels:label(z-.47j-(.39 if cut and k==.75 and (t<14 or 67<=t<90 or 103<=t<120) else 0),str(k),c,24)
  return p
 def bar(y,v):
  path([-2.9+y*1j,2.9+y*1j],G,.23)
  if v:path([-2.9+y*1j,(v-.5)*5.8+y*1j],B,.23)
  num(f'{v:.2f}',-1.7,y-.71,B);num(f'{1-v:.2f}',1.7,y-.71,G)
 def mapping(u,reverse=False):
  top=rail(3.57,reverse);bot=rail(.29,not reverse)
  txt('실제 출력  q' if reverse else '입력  p',4.67,M if reverse else W,29)
  for i in range(9):
   v=i/8;q=.25+.5*v;c=G if i==0 else B if i==8 else W
   a,b=(top(q),bot(v)) if reverse else (top(v),bot(q))
   path([a,b],grid,.025)
   mark(a,c,.08);mark(mix(a,b,u),c,.124 if i in (0,8) else .075)
  txt('복원한 입력  p' if reverse else '실제 출력  q',-1.02,W if reverse else M,28)
 if t<14:
  v=.74 if t<6 else .9
  txt('첫 번째 상태의 확률',4.82,S,28)
  p=rail(3.51,True);q=rail(.25,False,4.45,-.64)
  a,b=p(v),q(2*v-.5)
  path([a,b],grid);mark(a,M if v<.75 else G,.13)
  label(a+.48j,str(v),W)
  h=E(1.5,3) if t<6 else E(7,3)
  mark(mix(a,b,h),M if v<.75 else R,.16)
  txt('q → p',1.83,G,42,-1)
  if h==1:label(b+.46j-.54,'0.98' if t<6 else '1.30',M if t<6 else R)
  txt('T⁻¹ T = I' if t<6 else '1.30 > 1' if t>=10 else 'T⁻¹',-1.66,W if t<6 else R,41)
  txt('원래 입력으로 복원' if t<6 else '확률의 범위를 벗어났다' if t>=10 else '같은 역행렬을 적용하면',-3.17,S,29)
 elif t<28:
  h=E(14,3);p=.5+.28*math.sin(pi*h)-.5*E(22,1)+E(23,4)
  o=-2.24+.21j
  for j in range(6):
   a=o+j*.9;b=o+j*.9j
   path([a,a+4.5j],grid,.023);path([b,b+4.5],grid,.023)
  label(o+4.99,'p₁',B);label(o+4.98j,'p₂',G)
  z=o+4.5*(p+1j*(1-p))
  path([o+4.5*p,z],B);path([o+4.5j*(1-p),z],G)
  if t>=23:path([o+4.5j,z],M,.084)
  mark(z,W,.133)
  bar(-.88,p)
  txt('첫 번째 상태',-2.47,B,23,-1.76);txt('두 번째 상태',-2.47,G,23,1.76)
  if t>=18:txt('p₁, p₂ ≥ 0' if t<20 else 'p₁ + p₂ = 1',-3.61,W,35)
 elif t<50:
  mat(3.78)
  v=.75
  if t<36:
   h=E(31,3)
   txt('첫 번째 상태에서 출발',1.81,S,28)
   v=1-.25*h
  else:
   first=t<43
   v=1-.25*E(38,4) if first else .25*E(45,4)
   txt('(1, 0)' if first else '(0, 1)',1.81,B if first else G,36)
  bar(.8,v)
  p=rail(-1.21)
  mark(p(v),W,.146)
  txt('첫 번째 상태의 확률',-2.59,S,27)
  if 34<=t<36:txt('각 열의 합은 1',-3.63,M,29)
  if 42<=t<43 or t>=49:txt('(0.75, 0.25)' if t<43 else '(0.25, 0.75)',-3.6,M)
 elif t<67 or 90<=t<103:
  rev=t>=97
  mapping(E(50,4) if t<57 else E(57,4) if t<67 else E(90,5) if t<97 else E(97,4.8),rev)
  txt(state([(50,'q = 0.75p + 0.25(1 − p)'),(54,'q = 0.25 + 0.5p'),(62,'det T = 0.75² − 0.25²'),(65,'det T = 0.5 ≠ 0'),(90,'q = 0.25 + 0.5p'),(97,'p = 2q − 0.5')]),-2.24,W,31)
  txt(state([(50,'0.25 ≤ q ≤ 0.75'),(62,'= 0.5'),(65,'역행렬 존재'),(90,'두 점 사이의 거리는 절반'),(97,'0 ≤ p ≤ 1')]),-3.46,G,31)
 elif t<90 or 103<=t<120:
  v=.74 if t<75 else .9
  h=E(69.5,3) if t<75 else E(78,4) if t<90 else E(107,4)
  mat(4.16,'T⁻¹')
  txt('(0.74, 0.26)' if v<.75 else '(0.90, 0.10)',2.43,W,34)
  p=rail(1.49,True)
  mark(p(v),W,.141)
  q=rail(-1.02,False,4.38,-.65)
  a=p(v);b=q(2*v-.5)
  path([a,b],S,.032);mark(mix(a,b,h),M if v<.75 else R,.14)
  txt('p = 2q − 0.5',.13,G,31,-1.04)
  if h==1:
   txt('(0.98, 0.02)' if v<.75 else '(1.30, −0.30)',-2.47,M if v<.75 else R,37)
  txt(state([(67,'실제 출력 범위 안'),(75,'0.90 > 0.75'),(81,'확률 선분 밖'),(84,'1.30 − 0.30 = 1'),(87,'−0.30 < 0'),(103,'정방향으로 도달 불가'),(112,'역행렬은 존재한다'),(116,'전체에서 유효한 확률 변환은 아니다')]),-3.68,W,27)
 elif t<138:
  top=rail(3.74);bot=rail(.2)
  swap=t>=135
  h=E(120,4) if t<127 else E(127,4) if t<132 else E(132,2) if not swap else E(135,2)
  for i in range(9):
   v=i/8;out=1-v if swap else v
   a,b=top(v),bot(out)
   c=B if i==8 else G if i==0 else S
   if t<127:b=bot(mix(.25+.5*v,v,h))
   path([a,b],c if i in [0,8] else grid,.04)
   mark(a,c);mark(b if t<127 or swap else mix(a,b,h),c,.13 if i in [0,8] else .058)
  txt('전체 입력' if not swap else '대응 관계  ·  교환',4.86,W,29)
  if t<132:
   txt('출력 범위가 선분 전체여야 한다',-1.73,W,28)
   txt('역행렬도 확률행렬' if t<127 else '양 끝점  ↔  양 끝점',-3.18,G,31)
  else:mat(-2.37,'X' if swap else 'I')
 elif t<155:
  def triangle(x,y,r,perm):
   ps=[x+y*1j+r*unit(pi/2+j*2*pi/3) for j in range(3)]
   path(ps+[ps[0]],S,.046)
   for i,j in enumerate(perm):mark(ps[i],[B,G,M][j],min(.18,r*.18))
  import itertools
  if t<142:
   triangle(0,2.08,2.55,[0,1,2])
   txt('세 상태의 확률 단체',-1.53,W,30)
   txt('순수 상태  ↔  꼭짓점',-2.96,G,33)
  else:
   for j,perm in enumerate(itertools.permutations(range(3))):
    x=(j%3-1)*2.31;y=3.73-2.63*(j//3)
    if t>=142+.44*j:triangle(x,y,.96,perm)
    if t>=147 and j==min(5,int((t-147)*.86)):arc(x+y*1j,1.13,c=M,w=.03)
   txt('3! = 6',-1.21,W,35)
   txt('n개 상태  →  n!개 순열' if t<147 else '유한한 순열은 서로 떨어져 있다',-2.48,G,29)
   if t>=150:txt('연속적인 경로는?',-3.63,M,29)
 else:
  o=2.68j;r=2.22
  a=pi/2*(E(158,5)-E(164,3.6)+.5*E(168,4.8))
  arc(o,r,c=grid);path([o-r,o+r],grid);path([o-r*1j,o+r*1j],grid)
  for j,c in enumerate([B,G]):
   z=o+r*unit(a+j*pi/2);arr(o,z,c);mark(z,c)
  z=.32*unit(a);path([o+z,o+z+1j*z,o+1j*z],W,.031)
  txt('ψ = (α, β)    →    Uψ' if t<162 else 'U†U = I' if t<164 else 'U⁻¹ = U†' if t<168 else '고전 확률  ·  유한한 순열',-.4,W,31)
  bar(-1.45,math.cos(a)**2)
  txt('첫 벡터의 측정 확률',-2.9,S,23)
  txt('|α|² + |β|² = 1' if t<168 else '양자 진폭  ·  연속적인 회전',-3.84,M,30)
 return im


