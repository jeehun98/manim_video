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
 title=state([(0,'두 책의 정보는 어디로 갈까?'),(6,'정보는 사라질 수 있을까?'),(10,'글자를 불태우면'),(21,'모든 변화를 되감는다면'),(28,'정보 보존의 수학'),(33,'두 상태, 두 벡터'),(37,'고립된 계의 시간 변화'),(44,'회전해도 변하지 않는 것'),(50,'다른 상태는 다르게 남는다'),(57,'시간 변화를 되돌리면'),(61,'블랙홀에 들어가면?'),(72,'외부에서 구별할 수 있을까?'),(78,'내부에 남아 있다면?'),(83,'호킹 복사'),(90,'블랙홀이 증발하면'),(95,'복사에는 무엇이 남을까?'),(102,'다른 시작, 같은 끝?'),(108,'유니터리성과의 충돌'),(112,'블랙홀 정보 역설'),(115,'정보는 어디에 담길까?'),(120,'두 배열에 숨은 규칙'),(130,'입자 사이의 상관관계'),(139,'정보 보존의 단서'),(145,'크기가 두 배가 되면?'),(153,'지평선의 면적 법칙'),(157,'홀로그래피 원리'),(165,'정보는 어디로 갔을까?'),(170,'정보와 공간의 관계')])
 txt(title,6.28,W,36)
 line((-3.65,5.66),(3.65,5.66),grid);line((-3.65,5.66),(-3.65+7.3*t/176,5.66),G)
 _,_,s=caps[bisect.bisect_right(capstarts,f)-1]
 if len(s)>16:
  j=min((i for i,c in enumerate(s) if c==' '),key=lambda i:abs(i-len(s)/2)+(3 if s[i+1:i+2] in ['수','것','두'] else 0))
  s=s[:j]+'\n'+s[j+1:]
 txt(s,-5.87,W,29,-.14)
 def box(z,w,h,c):
  draw.rectangle([xy(pt(z-w/2+h*.5j)),xy(pt(z+w/2-h*.5j))],fill=c)
 def book(z,i,k=1):
  if k<.06:return
  def panel(x,y,w,h,c):box(z+k*(x+y*1j),w*k,h*k,c)
  c=[B,G][i]
  panel(0,0,1.34,1.76,c);panel(.035,-.74,1.22,.15,W)
  panel(0,.09,1.32,1.49,['#163E67','#674729'][i])
  panel(-.5,.08,.05,1.5,c)
  for j in range(4):panel(-.27+.19*j,.49,.12,.075,c if (j+i)%2 else W)
  if k>.47:label(z+.01j,'AB'[i],c,int(k*39))
  panel(.06,-.45,.69,.035,c)
 def hole(z,r):
  if r<.02:return
  n=max(4,round(3.38*r*sc));a,b=xy(pt(z))
  tex=horizon(n)
  if r>1.98:
   cut=max(0,round(2.42*sc)-b+n//2);tex=tex.crop((0,cut,n,n));b+=cut
  im.paste(tex,(a-n//2,b-n//2),tex)
 def pair(a,b,c=G):
  txt(a,-2.29,S,28);txt(b,-3.57,c,32)
 def badge(z,i):
  mark(z,[B,G][i],.326);label(z,'AB'[i],bg,26)
 def stars():
  for x,y,v in sky:dot((x,y),['#203349','#33465B','#455D79'][int(v*3)],.009+.012*v)
 if t<10 or 61<=t<95:
  stars()
  u=E(1.48,3.48) if t<10 else 1-E(63,1.9)+E(67,4.5)
  for i in range(2):
   x=(i-.5)*3.62;o=x+1.01j
   radius=(.88+.14*u)*(1-E(90,4.8))
   if 83<=t<95:
    for k in range(19):
     h=((t-83)*.44+k/19)%1
     if h>(t-83)*.44:continue
     a=k*2.4+.15*t
     arc(o,radius*1.09+h*1.05,a,.134,[W,M,S][k%3],.026)
   hole(o,radius)
   if u<1:book(o+3.04j*(1-u*u),i,1-u**3)
   if t>=78 and t<83:
    badge(o,i);label(o-.59j,'?',W,24)
   if (t>=5 and t<10) or 72<=t<78:
    label(x+3.84j,'M, Q, J' if t>=72 else 'AB'[i],W if t>=72 else [B,G][i],32)
  if t<10:pair('서로 다른 두 기록','블랙홀 안에서도 구별될까?')
  elif t<72:pair('같은 조건의 두 실험','같은 질량  ·  다른 기록')
  elif t<78:pair('질량  ·  전하  ·  각운동량','고전적 정상 상태의 외부는 같다')
  elif t<83:pair('내부에 기록이 남는다는 가정','외부에서 보이지 않아도 보존 가능')
  elif t<90:pair('스티븐 호킹  ·  1974','에너지를 방출하는 블랙홀')
  else:pair('복사 에너지 증가  ·  질량 감소','완전히 증발한다고 가정하면?')
 elif t<33:
  h=E(12,7)-E(21,6.3)
  o=1.9j
  if h<.92:
   box(o,3.54,4.53,'#172B3E')
   box(o+(2.2*h)*1j,3.32,4.3*(1-h),'#E6DBBD')
   for k in range(9):
    y=3.57-k*.4
    if y>-.2+4.3*h:box(-.17*(k%3)+y*1j,2.63-.34*(k%3),.092,'#374052')
   if h>.01:path([x+(-.24+4.3*h+.055*math.sin(11*x+4*t))*1j for x in np.linspace(-1.67,1.67,100)],G,.08)
  for x,y,k,d in ash:
   w=max(0,min(1,(h-y)*2.3))
   if w<=0:continue
   p=x*3.22+(-.23+4.3*y)*1j
   q=3.25*d+(-.8+5.58*k)*1j
   mark(p*(1-w)+q*w+math.sin(w*pi)*.46j,[S,G,'#FF9860',W][int(k*4)],.023+.019*w)
  if t<21:pair('종이와 주변을 함께 추적','재   ·   기체   ·   빛과 열')
  elif t<28:pair('주변의 변화까지 모두 되돌리면','원칙적으로 복원 가능')
  else:pair('처음의 기록을 다시 구별할 수 있다','상태의 차이는 어떻게 보존될까?')
 elif t<61:
  o=1.87j;r=2.26;a=2.34*(E(37,19)-E(57,3.4))
  arc(o,r,c=grid);path([o-r,o+r],grid);path([o-r*1j,o+r*1j],grid)
  for i in range(2):
   q=unit(a+i*pi/2);z=o+r*q
   arr(o,z,[B,G][i]);badge(z+.46*q,i)
   if a>.01:arc(o,r,i*pi/2,a,[B,G][i],.024)
  z=.31*unit(a);path([o+z,o+z+1j*z,o+1j*z],W,.035)
  if t<37:pair('서로 구별되는 두 상태','⟨A, B⟩ = 0')
  elif t<44:pair('유니터리 변환','U† U = I')
  elif t<50:pair('두 길이는 1  ·  각도는 90°','⟨UA, UB⟩ = ⟨A, B⟩')
  elif t<57:pair('같은 변환을 거쳐도','UA ≠ UB')
  else:pair('반대 방향으로 회전','U⁻¹ = U†')
 elif t<115:
  for i in range(2):
   x=(i-.5)*3.63
   book(x+4.07j,i,.8)
   arr(x+3.12j,x+2.13j,[B,G][i])
   for j in range(65):
    z=(.36+.96*math.sqrt(j/65))*unit(j*2.4+.24*t)
    mark(x+.55j+z,[S,G,W,M][j%4],.038+.02*(j%2))
  if t>=102:txt('=',.55,R,49)
  txt('열적 복사  ·  개념도',-1.31,S,24)
  if t<102:pair('호킹의 초기 반고전적 계산','세부 기록이 드러나지 않는다')
  elif t<108:pair('복사 전체에도 차이가 없다면','두 상태를 구별할 수 없다',R)
  else:pair('서로 다른 입력이 같은 출력으로?','UA ≠ UB',R)
 elif t<139:
  h=E(115,4.5);v=E(130,4)
  for i,bits in enumerate([bits1,bits2]):
   y=[3.74,1.32][i]
   for j,b in enumerate(bits):
    x=(j-3.5)*.875;z=x+y*1j;c=[B,G][i]
    z+=(1-h)*(.82*unit(j*2.4+t*.5))+.29j*v*math.sin(2*j+i+t)
    if 120<=t<130:label(z,b,c,34)
    else:mark(z,c,.111)
    if i==1 and (126<=t<130 or t>=134):
     if j<=8*E(126 if t<130 else 134,3.4):
      q=x+3.74j+.29j*v*math.sin(2*j+t)
      u=(q-z)/abs(q-z);same=bits1[j]==b
      path([z+.33*u,q-.33*u],M if same else V,.04)
      if t<130:label(x-.17j,'0' if same else '1',M if same else V,32)
  if t<120:pair('입자 하나씩만 본다면','관계를 놓칠 수 있다')
  elif t<130:
   txt('두 비트열의 비교  ·  비유',4.94,S,26)
   pair('같으면 0   ·   다르면 1','0과 1이 번갈아 나타난다' if t>128 else '같은 자리끼리 비교하기')
  else:pair('복사 입자들의 관계  ·  개념도','상관관계에 남을 수 있는 정보')
 elif t<145:
  txt('복사 엔트로피',4.77,W,29)
  o=-2.87+.03j
  arr(o,o+4.08j,S,.04);arr(o,o+5.9,S,.04)
  label(2.54-.48j,'시간',S,23)
  for i in range(2):
   u=E(139+i*1.1,3.7)
   path([o+5.58*x+3.7j*(min(x,1.55*(1-x)) if i else x) for x in np.linspace(0,u,135)],[R,M][i],.062)
  txt('초기 계산',3.59,R,22,1.01);txt('페이지 곡선',.71,M,23,.1)
  pair('일부 중력 모형의 계산  ·  개념도','정보 보존과 일치하는 결과')
 else:
  stars()
  o=2.12j
  h=E(145,4);w=E(151,4.4);v=E(157,5.8)
  r=1.29*(1+h)-.82*v
  center=o-1.87*v
  if w>.75 and v<.25:hole(center,r*.985*min(1,(w-.75)*4)*(1-v*4))
  cloud(im,xy(pt(center)),sc*r,t,w*(1-v))
  if 145<=t<157:
   path([o,o+r],W,.033);label(o+.5*r+.34j,'r' if h<1 else '2r',W,27)
   if t<151:pair('반지름 2배  →  부피 8배' if h==1 else '유클리드 구의 부피','V ∝ r³',B)
   else:
    txt('사건의 지평선  ·  구형',-1.31,G,27)
    pair('반지름 2배  →  면적 4배','S ∝ A ∝ r²')
  else:
   if v>.08:
    p=o+1.91;d=1.39*v
    for j in range(11):
     x=d*(j/5-1)
     path([p+x-1j*d,p+x+1j*d],grid,.027);path([p-d+1j*x,p+d+1j*x],grid,.027)
    for k,(x,y,m) in enumerate(pixels):
     mark(p+d*(x+1j*y),[G,'#A87944','#FFF0C3'][m],.043*v)
   if v>.93:
    txt('3차원 내부',-.28,B,26,-1.87);txt('2차원 경계',-.28,G,26,1.91)
    txt('↔',2.12,W,24,.07)
   if t<165:pair('두 가지 기술  ·  대응의 개념도','내부의 물리와 경계의 이론')
   elif t<170:pair('두 책의 정보는 보존될까?','블랙홀 정보 역설')
   else:pair('공간의 경계가 담는 정보','정보와 공간은 어떻게 연결될까?')
 return im

from functools import lru_cache
rng=np.random.default_rng(72)
sky=rng.uniform([-3.65,-.79,0],[3.65,5.24,1],(143,3))
ash=rng.uniform([-.5,0,0,-1],[.5,.84,1,1],(460,4))
bits1='10110100';bits2='11100001'
pixels=[(i/5,j/5,int(rng.integers(3))) for i in range(-5,6) for j in range(-5,6) if rng.random()>.22]
@lru_cache(32)
def horizon(n):
 y,x=np.mgrid[-1.69:1.69:complex(n),-1.69:1.69:complex(n)]
 r=np.hypot(x,y);a=np.arctan2(y,x)
 noise=.72+.23*np.sin(19*a+45*r)+.19*np.sin(31*a-62*r)
 glow=np.exp(-abs(r-1)*7)*noise+np.exp(-abs(r-1)*98)*1.1
 glow*=1-.35*np.cos(a-.7)
 rgba=np.stack([255*glow,156*glow**1.28,69*glow**1.7,255*np.clip((1.67-r)*3,0,1)],axis=2)
 rgba[r<.974]=[1,3,8,255]
 return Image.fromarray(np.clip(rgba,0,255).astype('uint8'))
xyz=rng.normal(size=(2300,3));xyz/=np.linalg.norm(xyz,axis=1)[:,None]
rad=rng.uniform(size=len(xyz))**(1/3)
def cloud(im,p,r,t,w):
 a=t*.36;x,y,z=xyz.T
 d=rad*(1-w)+w
 X=(x*math.cos(a)-z*math.sin(a))*d;Z=(x*math.sin(a)+z*math.cos(a))*d
 Y=(.91*y*d+.4146*Z)
 mask=Z*.91-.4146*y*d>0
 ix=np.rint(p[0]+r*X).astype(int);iy=np.rint(p[1]-r*Y).astype(int)
 draw=ImageDraw.Draw(im)
 if w>.05:draw.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),outline='#AB7841',width=max(1,int(r/105)))
 for front in [False,True]:
  c0=np.array([100,187,255]);c1=np.array([255,173,67])
  color=tuple(((c0*(1-w)+c1*w)*(1 if front else .41)).astype(int))
  pts=list(zip(ix[mask==front].tolist(),iy[mask==front].tolist()))
  draw.point(pts,fill=color)
  if r>112:
   for j in range(1,round(r/92)+1):draw.point([(x+j,y) for x,y in pts],fill=color);draw.point([(x,y+j) for x,y in pts],fill=color)




