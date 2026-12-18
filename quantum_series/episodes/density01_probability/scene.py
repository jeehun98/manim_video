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
audio=out/'확률.mp3'
def seconds(s):
 h,m,s,ms=map(int,re.split('[:,]',s));return 3600*h+60*m+s+ms/1000
rows=[]
for block in (here/'captions.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
 idx,times,s=block.splitlines()
 rows.append([int(idx),*map(seconds,times.split(' --> ')),s])
# Internal caption changes use pauses in the supplied recording.
cuts={
1:[(1.5,'벡터는')],2:[(7.6,'변환하면,')],4:[(14.12,'상태벡터를'),(17.56,'정사영하고,')],5:[(22.12,'각각')],6:[(26.92,'있지만,'),(28.54,'제곱하면')],7:[(32.96,'부호가')],8:[(38.13,'축을')],9:[(41.41,'상태벡터는'),(43.66,'일치하고,')],10:[(48.43,'측정에서는'),(50.55,'상태를')],11:[(55.15,'이유를')],12:[(58.53,'각각'),(60.46,'하고,'),(62.76,'벡터와')],13:[(65.88,'전개하면'),(68.16,'아니라,')],14:[(74,'위해서는'),(76.42,'아니라,')],16:[(85.13,'벡터를'),(86.78,'곱하면,'),(88.66,'곱을')],17:[(92.25,'대각선에는')],18:[(97.56,'바깥에는'),(100.1,'나타나므로,')],19:[(104.24,'행렬만으로도')],20:[(108.57,'벡터를')],21:[(113.08,'각각')],22:[(117.94,'평균하면')],23:[(121.15,'정규화하면')],24:[(128.1,'혼합하면,'),(129.76,'측정하더라도')],25:[(134.45,'상태벡터만으로는')],26:[(138.94,'평균하면,'),(141.48,'상쇄되고')],27:[(144.54,'이용하면')],28:[(150.74,'확장하면,'),(152.74,'아니라')],29:[(157.91,'방식을')],30:[(160.86,'밀도행렬은'),(162.63,'않는'),(164.41,'보존하면서,'),(167.83,'과정까지')]}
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

# State identities are cyan and rose. Measurement outcomes are gold and blue.
H=[X,Y]; K=[G,Z]; L=[281,765]
vec=[direction(pi/4),direction(3*pi/4)]
def mathtext(x,y,s,n=55,h=W,a=1):txt(x,y,s,n,h,1,a)
def title(s,a=1):txt(520,224,s,51,W,a=a)
def label(x,y,j,a=1):
 dot((x-87,y),9,H[j],a);txt(x+14,y,'상태 '+['A','B'][j],42,H[j],a=a)
def pct(p):return ('%.1f'%(100*clamp(p))).removesuffix('.0')+'%'
def box(x,y,w,h,color,alpha):
 c.rectangle(x-w/2,y-h/2,w,h);ink(color,alpha);c.fill()
def bars(x,y,p,width=350,alpha=1):
 for j,v in enumerate((p,1-p)):
  q=y+109*j;h=K[j]
  mathtext(x-width/2+17,q,['u','v'][j],45,h,alpha)
  a=x-width/2+61;b=x+width/2-110
  ln((a,q),(b,q),D,14,alpha)
  if v>.00001:ln((a,q),(a+(b-a)*v,q),h,14,alpha)
  mathtext(x+width/2-31,q,pct(v),42,h,alpha)
def axes(o,r,t,labels=True):
 ring(o,r,D,3)
 for j,h in enumerate(K):
  e=direction(t+j*pi/2)
  ln(o-e*r,o+e*r,h,3,.56)
  arrow(o+e*(r-38),o+e*(r+7),h,4)
  if labels:mathtext(*(o+e*(r+34)),['u','v'][j],43,h)
 dot(o,6,W)
def project(o,r,j,t,u=1,square=0):
 tip=o+r*vec[j]
 for k,h in enumerate(K):
  e=direction(t+k*pi/2);length=vec[j]@e
  delta=r*e*length;foot=o+delta
  # Construct the square on the side opposite the state vector.
  side=np.array([-delta[1],delta[0]])
  if side@(tip-o)>0:side=-side
  side*=square
  if square:
   corners=[o,foot,foot+side,o+side,o]
   path(corners,h,a=square*.22,fill=True);path(corners,h,3,square*.83)
  if u:
   ln(tip,mix(tip,foot,u),h,4,.98,dash=True)
   ln(o,foot,h,9,u)
   if dist(foot,tip)>20 and dist(foot,o)>20:
    dx=-e*np.sign(length)*15;dy=(tip-foot)/dist(tip,foot)*15
    path([foot+dx,foot+dx+dy,foot+dy],M,2,u)
   dot(foot,9,h,u)
 arrow(o,tip,H[j],7);point(tip,H[j],10)
def splitplot(j,x,y,r,t,proj=1,sq=0):
 o=np.array([x,y]);axes(o,r,t);project(o,r,j,t,proj,sq)
def opening():
 split=at(3.5,5.35);t=pi/4*at(35.35,39.85)
 if T<10.25:title('서로 수직인 두 상태',1-at(9.65,10.25))
 elif T<12.75:title('무엇이 사라졌을까?',at(10.25,10.72))
 elif T<20.2:title('정사영의 길이에서 확률로')
 elif T<30.5:title('두 성분을 제곱하면')
 elif T<35.35:title('사라진 부호')
 elif T<46.65:title('두 축만 돌려 보면')
 else:title('이제는 구분할 수 있다')
 for j,x in enumerate(L):
  o=np.array([ler(520,x,split),ler(711,670,split)])
  r=ler(309,177,split);p=o+vec[j]*r
  if not j or split:group(lambda:axes(o,r,t),1-.98*sin(pi*split))
  u=at(5.4,6.6)-at(11.8,12.8)+at(14.15,17.45)-at(19.65,20.18)+at(20.2+1.6*j,22.55+1.7*j)
  sq=at(17.55,19.2)-at(20.15,21)+at(26.97,28.49)-at(34.62,35.35)
  project(o,r,j,t,u,sq)
  label(ler(520+(1-2*j)*258,x,split),ler(394,355,split)+(2*j-1)*64*sin(pi*split),j)
  if T>=35.35:
   ring(o,75,G,4,1,-t,0)
   a=at(40+3.6*j,41.4+3.6*j)-at(46.3,47)
   ring(p,22+17*(1-a),H[j],4,a)
  prob=(vec[j]@direction(t))**2
  bars(x,1260,prob,366,(at(6.35,8.35)-at(12,12.75)+at(18,19.92)-at(20.2,21.2)+at(27.2,29.38)))
  if 20.2<=T<35.35:
   for k in range(2):
    xx=x+(2*k-1)*102
    reveal=at(20.5+1.8*j+.35*k,21.85+1.8*j+.35*k)
    neg=j==1 and k==0
    # The signed coefficient remains visible while its square changes.
    mathtext(xx,972,['u','v'][k],41,K[k],reveal)
    coef=('−' if neg else '')+'1/√2'
    if 26.95<T<30.5:coef='('+coef+')²'
    mathtext(xx,1050,coef,42,H[j] if neg else W,reveal)
    if T<30.5:
     z=at(26.95+.33*k,28.6+.33*k)
     mathtext(xx,1150,'0.5',49,K[k],z)
     mathtext(xx,1100,'↓',30,K[k],z)
  if 30.5<=T<35.35:
   mathtext(x,1154,['(1/√2)²','(−1/√2)²'][j] if T<33.65 else '0.5',53,H[j])
   if j:ln((x-74,1098),(x-32,1098),Y,6,at(30.6,31.9)-at(33,33.65))
 if T<4.2:
  o=np.array([520.,711.]);a,b=vec[0]*45,vec[1]*45
  path([o+a,o+a+b,o+b],W,4,at(.4,1.6)-at(3.35,3.65))
  mathtext(520,1130,'A · B = 0',69,W,at(1,2.5)-at(3.5,4.18))
 elif T<12.75:
  mathtext(520,1056,'50 : 50   =   50 : 50',58,W,at(7.7,9.5))
 elif T<20.2:
  mathtext(520,1036,'P(u) = |u · ψ|²',65,G,at(14.4,16.6))
 elif T>=35.35:
  if T<40:mathtext(520,1054,f'{degrees(t):.0f}°',68,G)
  else:
   for j,x in enumerate(L):
    mathtext(x,1054,['A = u','B = v'][j],56,H[j],at(40+3.5*j,41.5+3.5*j))
   txt(520,1467,'같은 두 상태  ·  달라진 측정 기준',36,M,a=at(48,50))
def cell(o,d,k):return np.array(o)+np.array([k%2-.5,k//2-.5])*d
def bracket(o,w,h,a=1):
 for j in [-1,1]:
  x=o[0]+j*w/2;y=o[1]
  path([(x-21*j,y-h/2),(x,y-h/2),(x,y+h/2),(x-21*j,y+h/2)],M,4,a)
def matrix(o,d,vals,colors=None,a=1,n=53,focus=None):
 bracket(o,2*d+26,2*d,a)
 for k,val in enumerate(vals):
  p=cell(o,d,k);h=colors[k] if colors else W
  box(*p,d-8,d-8,h,a*(.055+.15*(focus[k] if focus else 0)))
  mathtext(*p,val,n,h,a)
def numeric(j):return ['0.5','−0.5' if j else '0.5','−0.5' if j else '0.5','0.5']
def shades(j):return [Z,H[j],H[j],Z]
def compare(y,d,alpha=1,focus=None):
 for j,x in enumerate(L):
  label(x,y-d-82,j,alpha)
  matrix((x,y),d,numeric(j),shades(j),alpha,49,focus)
def algebra():
 if T<56.9:
  title('같은 확률에서 다른 결과로')
  for j,x in enumerate(L):
   t=pi/4*(1-at(53,55.5))
   z=at(55.45,56.9)
   group(lambda:splitplot(j,ler(x,512,z),ler(670,617,z),ler(177,230,z),t,1-z),1-z*j)
   bars(x,1260,(vec[j]@direction(t))**2,350,1-z)
   label(x,355,j,1-z)
  return
 title('두 성분이 함께 만드는 항')
 o=np.array([512.,617.]);r=230
 t=pi/4*at(60.45,62.8)
 axes(o,r,0,False)
 end=o+r*direction(ler(pi/4,1.055,at(56.9,58.8)))
 foot=np.array([end[0],o[1]])
 ln(o,foot,Z,8);ln(foot,end,Y,7);arrow(o,end,W,6)
 mathtext(*(mix(o,foot,.5)+np.array([0,42])),'a',53,Z)
 mathtext(*(mix(foot,end,.5)+np.array([41,0])),'b',53,Y)
 if T>59.8:
  e=direction(t);q=o+e*(e@(end-o))
  arrow(o,o+r*e,G,6);mathtext(*(o+(r+41)*e),'u',47,G)
  ln(end,q,G,4,dash=True);point(q,G,9)
 mathtext(520,944,'ψ = (a, b)       u = (1, 1) / √2' if T>=62.8 else 'ψ = (a, b)',52,W,at(57,58.5)*(1-at(70.65,71.5)))
 if T<64.55:
  mathtext(520,1134,'u · ψ = (a + b) / √2',65,G,at(60.55,62.7))
  mathtext(520,1330,'P(u) = (a + b)² / 2',64,W,at(62.9,64.28))
 else:
  mathtext(520,1081,'P(u) = (a + b)(a + b) / 2',56,W)
  u=at(64.55,66)
  mathtext(115,1246,'½ (',57,W,u)
  mathtext(879,1246,')',57,W,u)
  for k,(s,h) in enumerate(zip(['a²','ab','ba','b²'],[Z,G,G,Y])):
   start=65.3+[0,2.51,3.26,1.12][k]
   mathtext(250+180*k,1246,s,61,h,.24*u*(1-at(start,start+1.12)))
   v=at(start,start+1.12)
   q=mix((400+66*k,1099),(250+180*k,1246),v)
   mathtext(*q,s,61,h,v)
   if k:mathtext(160+k*180,1246,'+',43,M,u)
  mathtext(520,1421,'P(u) = ½ (a² + b²) + ab',60,G,at(69.1,70.48))
 if T>=70.6:
  # Substitute the original two states in the same expression.
  def examples():
   box(522,625,967,651,B,1)
   for j,x in enumerate(L):
    label(x,389,j)
    mathtext(x,532,('a = −1/√2' if j else 'a = 1/√2'),49,H[j])
    mathtext(x,630,'b = 1/√2',49,W)
    mathtext(x,766,'½ − ½ = 0' if j else '½ + ½ = 1',57,H[j],at(74,77.5))
  group(examples,at(70.65,71.6))


def outer():
 title('성분의 곱을 한곳에')
 o=(589,896);d=222
 # The four products travel into the slots of the outer product.
 u=at(79.25,82.9)
 bracket(o,2*d+26,2*d,u)
 for k,s in enumerate(['a²','ab','ba','b²']):
  p=cell(o,d,k)
  h=Z if k in (0,3) else G
  box(*p,d-8,d-8,h,u*.09)
  q=mix((250+180*k,1246),p,at(79.25+(k//2)*1.4,81.48+(k//2)*1.4))
  mathtext(*q,s,66,h,1-.86*at(82.9,83.55)+.86*at(86.75+.72*k,87.75+.72*k))
 v=at(83.2,84.7);w=at(84.75,86.69)
 bracket((205,896),130,444,v)
 bracket((589,516),470,136,w)
 for k,s in enumerate('ab'):
  p=(205,785+222*k);q=(478+222*k,516)
  mathtext(*p,s,67,W,v)
  mathtext(*mix(p,q,w),s,67,G,w)
 for k in range(4):
  p=cell(o,d,k);q=(205,p[1]);b=(p[0],516)
  start=86.75+.72*k;v=at(start,start+.76);a=at(start,start+.18)-at(start+.68,start+1.06)
  if a:
   ln(q,p,X,4,a*.63);ln(b,p,G,4,a*.63)
   dot(mix(q,p,v),11,X,a);dot(mix(b,p,v),11,G,a)
  box(*p,d-8,d-8,G,.13*a)
 mathtext(520,1285,'ρ = ψ ψᵀ',72,W,at(85,87))
 txt(520,1417,'열벡터  ×  행벡터',39,M,a=at(85,87))
def readout():
 diag=1-at(95.8,96.55)
 title('대각선은 같은데' if T<95.8 else '차이는 대각선 바깥에' if T<102.7 else '행렬로 읽는 측정 확률' if T<106.75 else '왜 행렬이 필요할까?')
 z=at(90.65,91.88)
 for j,x in enumerate(L):
  center=mix((589,896),(x,620),z)
  size=ler(222,161,z)-48*sin(pi*z)
  label(x,377,j,z)
  matrix(center,size,['a²','ab','ba','b²'] if z<.8 else numeric(j),shades(j),1 if not j else ease((z-.74)/.22),49,[diag,1-diag,1-diag,diag])
 for j,x in enumerate(L):
  if T<102.7:
   for k in range(4):
    p=cell((x,620),161,k)
    side=k in (1,2);v=at(96.05,98.75) if side else at(91.65,93.65)
    target=(x-84+168*(k%2),1089)
    if v:
     a=(1-diag if side else diag)
     ln(p,mix(p,target,v),H[j] if side else Z,2,a*.45,dash=True)
     box(*target,145,94,B,a)
     mathtext(*mix(p,target,v),numeric(j)[k],48,H[j] if side else Z,v*a)
   mathtext(x,1260,('ab = −0.5' if j else 'ab = +0.5') if not diag else 'a² = b²',51,H[j] if not diag else Z,at(93,94) if diag else at(98.85,100.25))
  else:
   t=pi/4*at(102.7,105.6)
   axes(np.array([x,1050]),130,t)
   bars(x,1312,(vec[j]@direction(t))**2)
 if T<102.7:txt(520,1435,'같은 확률' if diag else '반대 부호',46,W,a=at(93.5,95) if diag else at(100,101.4))
 else:mathtext(520,849,'P(u) = uᵀ ρ u',51,W)
def average():
 title('두 상태를 반반씩 준비' if T<115.55 else '벡터를 평균하면')
 o=np.array([520.,832.]);r=330
 axes(o,r,0)
 for j in range(2):
  x=520+(1-2*j)*258
  label(x,375,j)
  mathtext(x,470,'50%',50,H[j],at(112,114))
  arrow(o,o+r*vec[j],H[j],8)
 left=o+r*vec[1];right=o+r*vec[0]
 u=at(115.55,117.8)
 ln(left,mix(left,right,u),W,4,u,dash=True)
 for j,p in enumerate((left,right)):
  dot(mix(p,(520,left[1]),u),12,H[1-j],u)
 n=at(119.9,121.34);q=o-[0,r*ler(1/sqrt(2),1,n)]
 arrow(o,mix(o,q,at(117,119.25)),W,9)
 if T<121.3:
  mathtext(520,1318,'(A + B) / 2 = (0, 1/√2)',59,W,at(115.55,117.65))
  txt(520,1445,'길이 1로 정규화',41,G,a=n)
 else:
  bars(520,1302,0,549)
  txt(520,1490,'하나의 순수 상태',37,M)
def mixture():
 title('실제로는 하나씩 무작위로 준비')
 t=pi*at(127.85,134.99)
 for j,x in enumerate(L):
  label(x,371,j)
  splitplot(j,x,651,172,t)
  mathtext(x,944,'× ½',49,H[j])
  bars(x,1036,(vec[j]@direction(t))**2,381)
 for j,x in enumerate(L):ln((x,1208),(520,1265),M,3,.7)
 for k in range(2):
  y=1324+109*k
  contributions=[.5*(z@direction(t+k*pi/2))**2 for z in vec]
  total=sum(contributions)
  mathtext(228,y,['u','v'][k],44,K[k])
  ln((278,y),(718,y),D,18)
  x0=278
  for j,v in enumerate(contributions):
   x1=x0+440*v*at(125.15,127.5)
   if x1>x0+.05:ln((x0,y),(x1,y),H[j],18)
   x0=x1
  mathtext(805,y,pct(total),50,K[k],at(126,127.5))
def cancel():
 title('두 행렬을 평균하면' if T<143.2 else '어느 축에서도 절반씩')
 u=at(138.9,141.6)
 for j,x in enumerate(L):
  mathtext(x,319,['½ ρ(A)','½ ρ(B)'][j],52,H[j])
  matrix((x,542),144,numeric(j),shades(j),1,49,[0,1,1,0])
 mathtext(520,542,'+',50,W)
 mathtext(520,809,'=',58,W,at(141.4,142.1))
 o=(520,1136);d=172
 bracket(o,2*d+26,2*d,at(136.5,138.2))
 for k in range(4):
  p=cell(o,d,k);diag=k in (0,3)
  for j,x in enumerate(L):
   q=cell((x,542),144,k)
   v=at(137.6,139.25) if diag else u
   if 0<v<1:
    dest=p+[(2*j-1)*66*(1-v),0]
    b=mix(q,dest,v)
    if .36<v<.92 and not diag:
     box(*b,95,65,B,.97)
     mathtext(*b,'+¼' if not j else '−¼',46,H[j],ease((v-.36)/.14)*ease((.92-v)/.15))
    else:dot(b,11,Z if diag else H[j],sin(pi*v)**.4)
  a=at(139.18,139.6) if diag else at(141.39,141.91)
  box(*p,d-9,d-9,Z if diag else M,a*(.17 if diag else .04))
  mathtext(*p,'0.5' if diag else '0',62,Z if diag else M,a)
 mathtext(520,1440,'¼ + ¼ = ½',58,Z,at(137.1,138.5)-at(139.3,139.84))
 mathtext(520,1440,'¼ − ¼ = 0',58,W,at(139.9,141.2)-at(142.7,143.2))
 if T>=143.2:
  def sample():
   box(520,599,964,670,B,1)
   t=pi*at(143.3,147.96)
   axes(np.array([308,564]),184,t);bars(755,513,.5,380)
   mathtext(520,1438,'P(u) = ½ (cos² θ + sin² θ) = ½',50,W)
  group(sample,at(143.2,143.83))
def phase():
 title('상대위상은 어디에 남을까?' if T<155.75 else '밀도행렬')
 # Pure state (1, exp(i phi))/sqrt(2); conjugate entries rotate oppositely.
 phi=pi*2*at(150.72,155.74)+pi*at(159.6,163.5)+pi*at(163.5,164.55)
 mixlevel=1-at(164.55,167.92)
 if T<159.6:
  mathtext(520,390,'ψ = (1, exp(iφ))ᵀ / √2',55,W)
 else:
  mathtext(520,390,'ρ = p AAᵀ + (1 − p) BBᵀ' if T>164.5 else 'ρ = ψ ψ†',54,W)
 o=(524,861);d=315
 bracket(o,2*d+32,2*d)
 for k in range(4):
  p=cell(o,d,k)
  diag=k in (0,3)
  box(*p,d-10,d-10,Z if diag else G,.09)
  if diag:mathtext(*p,'0.5',78,Z)
  else:
   a=phi*(1 if k==2 else -1);q=p+direction(a)*90*mixlevel
   ring(p,90,M,2,.7)
   for j in [0,pi/2]:
    v=direction(j)*103;ln(p-v,p+v,M,2,.45)
   arrow(p,q,X if k==2 else Y,5);point(q,X if k==2 else Y,8)
   mathtext(p[0],p[1]+128,('½ exp(iφ)' if k==2 else '½ exp(−iφ)') if T<164.55 else f'{.5*mixlevel:.2f}',34,W)
 if T<155.75:
  mathtext(520,1305,f'φ = {degrees(phi):.0f}°',58,G)
  mathtext(520,1430,'ρ = ψ ψ†',54,M)
 elif T<159.6:mathtext(520,1348,'ρ = ψ ψ†',76,G)
 elif T<164.55:
  mathtext(520,1309,'|a|² = |b|² = 0.5',54,Z)
  txt(520,1430,'대각선이 같아도 위상은 다르다',40,M)
 else:
  mathtext(520,1320,'p = '+pct((1+mixlevel)/2),53,W)
  txt(520,1442,'두 상태의 혼합',43,M)
def frame(t):
 global T
 clock.set_value(t);T=clock.get_value()
 ink(B);c.paint()
 parts=[(0,opening,'두 상태와 확률'),(52.8,algebra,'사라진 정보'),(79.25,outer,'네 개의 곱'),(90.65,readout,'행렬에 남은 정보'),(111.05,average,'벡터의 평균'),(125.05,mixture,'확률적 혼합'),(136.45,cancel,'행렬의 평균'),(148,phase,'복소수와 위상')]
 for j,(start,fn,labeltext) in enumerate(parts):
  stop=parts[j+1][0] if j+1<len(parts) else 171
  if start<=t<stop:txt(74,86,labeltext,34,X,left=True)
  group(fn,(at(start-.27,start+.27) if j else 1)-at(stop-.27,stop+.27))
 ln((421,86),(963,86),D,3);ln((421,86),(421+542*t/169.351,86),X,4)
 for a,b,s in caps:
  if a<=t<b:
   lines=wrap(s)
   for k,l in enumerate(lines):txt(500,1650+(k-(len(lines)-1)/2)*72,l,48,W)
   break
 c.get_target().flush()
if __name__=='__main__':
 if '--check' in sys.argv:
  ts=[3,8,29.5,38,47,62.9,77,86,91.6,100,104,123,129,139,140.4,146,154,169]
  (root/'media').mkdir(exist_ok=True)
  im=Image.new('RGB',(6*225,3*400))
  for j,t in enumerate(ts):
   frame(t);im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((225,400)),(j%6*225,j//6*400))
  im.save(root/'media/density01_check.jpg',quality=96)
 else:
  preview='--preview' in sys.argv
  dest=out/('density01_preview.mp4' if preview else 'density01.mp4')
  args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-i',str(audio)]
  if preview:args+=['-vf','scale=360:640']
  args+=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)]
  pr=subprocess.Popen(args,stdin=-1)
  for n in range(round(rows[-1][2]*30)):
   frame((n+.5)/30);pr.stdin.write(buf.data)
  pr.stdin.close();assert pr.wait()==0


