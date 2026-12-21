import sys,subprocess,functools
from math import *
import numpy as np,cairo
from PIL import Image,ImageDraw,ImageFont
from manim import Camera,ValueTracker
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
def font(size,kind):return ImageFont.truetype('C:/Windows/Fonts/'+['malgunbd.ttf','cambria.ttc','segoeui.ttf','cambriai.ttf','malgun.ttf','cambria.ttc'][kind],size,index=1 if kind==5 else 0)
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

def box(x,y,w,h,col,a):
 c.rectangle(x-w/2,y-h/2,w,h);ink(col,a);c.fill()
def circle(o,r,h=G,w=4,a=1,start=0,end=tau):
 if r<=0 or a<=0:return
 c.new_path();c.arc(*o,r,start,end);ink(h,a);c.set_line_width(w);c.stroke()

# Portrait Manim Camera. Geometry is evaluated at the frame midpoint.
import av,json

here=Path(__file__).resolve().parent
root=here.parents[1]
work=root/'media/bloom01'
work.mkdir(parents=True,exist_ok=True)
meta=json.loads((here/'timing.json').read_text(encoding='utf8'))
subs=meta['captions_ms']
warm='ff9779';cyan='a6ebff';light='f6f0d8';slate='142439'
def p(a,b):return ease((clock.get_value()-a)/(b-a))
def htext(y,s,n=40,col=W,x=524,k=0,a=1):
 if a<=0:return
 g=glyph(s,n,k);width=g.get_width()
 assert x-width/2>10 and x+width/2<1068,(s,width)
 txt(x,y,s,n,col,k,a)
def eq(y,s,n=56,col=W,x=524,a=1):htext(y,s,n,col,x,5 if any(ch in s for ch in "∠∇") else 3,a)
def header(ch,title):
 x=80
 txt(x,121,ch,31,Y,2,left=True)
 width=font(31,2).getlength(ch)
 ln((x+width+36,121),(992,121),D,2)
 ln((x+width+36,121),(ler(x+width+36,992,clock.get_value()/178.9),121),Y,3)
 htext(226,title,min(65,int(902/font(100,0).getlength(title)*100)))

O=524
def grid(y,z):
 for x in range(84,968,55):ln((x,y),(x,z),D,1.3,.36)
 for j in range(y,z+1,55):ln((84,j),(964,j),D,1.3,.36)
H={'A':(2,5,8),'B':(3,5,10),'C':(2,3,8),'D':(2,6,10)}
written=set(H['A']+H['B'])
def rect(x,y,w,h,col,a=1,fill=.11,r=14,lw=2):
 if a<=0:return
 c.new_path()
 for j,(u,v) in enumerate([(x+w/2-r,y-h/2+r),(x+w/2-r,y+h/2-r),(x-w/2+r,y+h/2-r),(x-w/2+r,y-h/2+r)]):
  c.arc(u,v,r,(j-1)*pi/2,j*pi/2)
 c.close_path();ink(col,fill*a);c.fill_preserve();ink(col,a);c.set_line_width(lw);c.stroke()
def flow(start,end,col,u=1,a=1,w=4):
 if u<=0 or a<=0:return
 x,y=start;z,q=end
 def at(v):return (ler(x,z,ease(v)),ler(y,q,v))
 path([at(u*j/32) for j in range(33)],col,w,a)
 if u<1:point(at(u),col,8)
def token(x,y,l,col,a=1,r=61):
 dot((x,y),r+8,col,.07*a);dot((x,y),r,slate,a);circle((x,y),r,col,3,a)
 txt(x,y,l,int(r*1.17),col,1,a)
def bitx(j):return O+89*(j-5.5)
def bits(y,active,selected={},a=1):
 for j in range(1,11):
  x=bitx(j);one=j in active;hi=selected.get(j)
  col=hi or (Y if one else D)
  rect(x,y,78,100,col,a,.27 if hi else .12,12,4 if hi else 2)
  txt(x,y,str(int(one)),56,col if hi or one else M,1,a)
  txt(x,y+88,str(j),34,hi or M,2,a)
def brace(y,w,col,s,a=1):
 path([(O-w/2,y-13),(O-w/2,y),(O+w/2,y),(O+w/2,y-13)],col,3,a)
 txt(O,y+58,s,47,col,3,a)
def opening(t):
 header('01    /    MEMBERSHIP','오류를 허용하는 저장 방식' if t<5.7 else '기록을 줄이는 방법' if t<11 else '어떤 정보만 남길까?')
 u=p(5.8,10.6);v=p(10.85,13.35)
 grid(410,1290)
 for j in range(14):
  y=487+49*j
  m=p(5.7+.14*j,9.1+.11*j)
  for i in range(10):
   x=bitx(i+1)
   val=((i*31+j*17+3)**2%23)%2
   txt(x,ler(y,1050,m),str(val),33,X if val else M,1,(1-m)*(.48+.46*cos(.62*t-.61*j)**2))
 htext(352,'원본 데이터',38,M,a=1-u)
 a=p(1.4,3.7)*(1-p(5.7,7.8))
 box(O,834,917,122,B,.93*a)
 htext(831,'이전에 들어온 값일까?',53,G,a=a)
 bits(1050,written if t<12.65 else set(),{},p(8.5,10.65)*(1-v))
 htext(669,'존재 여부만 확인',56,light,a=u)
 htext(777,'있을 수 있음',40,G,331,a=u);htext(777,'확실히 없음',40,Y,723,a=u)
 htext(1398,'정확도와 저장 공간',43,Y,a=p(3,5))
def demo(t):
 key='A' if t<28.9 else 'B' if t<36.05 else 'D' if t<48.3 else 'C'
 col={'A':X,'B':Y,'D':warm,'C':G}[key]
 title=('모두 0인 비트 배열' if t<17.65 else '하나의 입력, 세 개의 위치' if t<23.65 else
        key+'를 기록하는 과정' if t<31.95 else '남는 것은 비트뿐' if t<36.05 else
        'D를 넣은 적이 있을까?' if t<43.6 else '하나라도 0이면 확실히 없음' if t<48.3 else
        '넣지 않은 C를 찾으면?' if t<55.1 else 'A와 B가 남긴 흔적' if t<59.75 else '거짓 양성')
 header('02    /    INSERT' if t<36.05 else '03    /    LOOKUP',title)
 on=p(17.65,19.2)
 if t<17.65:
  yy=ler(790,1050,p(15.5,17.65))
  for j in range(1,11):
   x=bitx(j);a=p(13.35+.165*j,14.08+.165*j)
   rect(x,yy,78,100,D,a)
   txt(x,yy,'0',56,M,1,a);txt(x,yy+88,str(j),34,M,2,a)
  htext(512,'한 칸에 한 비트',46,light,a=p(14,15))
  brace(yy+160,880,Y,'m = 10',p(15,16.3))
  return
 start,stop={'A':(24.1,28.25),'B':(28.95,31.65),'D':(36.75,41.65),'C':(48.85,53.95)}[key]
 u=p(start,stop)
 keep=1-.72*p(32,34.5) if key=='B' else 1
 a=on*keep
 if t>=23.65:a*=p(start-.7,start+.1)
 token(O,434,key if t>=23.65 else 'x',col,a)
 if t>=23.65:
  txt(337,432,'입력' if t<36.05 else '조회',37,M,0,a)
 active=set() if key=='A' else set(H['A']) if key=='B' else written.copy()
 chosen={}
 for j,pos in enumerate(H[key]):
  x=248+j*276;dest=bitx(pos)
  b=p(19+.37*j,21.25+.45*j)*keep
  flow((O,506),(x,641),col,min(1,u*2.7) if t>=23.65 else b,b*.86)
  rect(x,699,161,104,col,b,.09,24)
  txt(x,698,['h₁','h₂','h₃'][j],55,col,5,b)
  v=clamp((u-.32-.1*j)/.43)
  if t<23.65:
   txt(x,850,'?',53,M,1,p(21,22.5))
   continue
  flow((x,759),(dest,982),col,v,a*.82)
  if v>.05:txt(x+49,794,str(pos),34,col,2,a*clamp(v*3))
  if v>=1:
   chosen[pos]=col if t<36.05 else (warm if pos not in written else G)
   if t<36.05:active.add(pos)
   dot((dest,984),7,col,a)
 if 32<t<36.05:chosen={}
 if 55.1<=t:
  for j in H['C']:chosen[j]=X if j in H['A'] else Y
 bits(1050,active,chosen)
 if t<23.65:brace(1210,880,Y,'m = 10')
 elif t<36.05:
  if t<31.95:
   htext(1278,'선택한 칸을 1로',48,col,a=p(start,start+.85))
   htext(1391,'5번은 이미 1이므로 그대로 유지' if key=='B' else '2   ·   5   ·   8',41,light,a=p(stop-.8,stop))
  else:
   htext(1281,'A와 B를 넣은 뒤',40,M)
   htext(1390,'1이 된 칸은 모두 5개',50,light,a=p(32.3,33.7))
 elif t<48.3:
  if u>.77:
   circle((bitx(6),1050),62,warm,3,p(41.1,42.15))
  htext(1283,'6번 위치가 0',50,warm,a=p(41.2,42.9))
  htext(1400,'D는 없음',53,light,a=p(43.65,45.3))
 else:
  if t<55.1:
   htext(1283,'세 칸이 모두 1',49,G,a=p(52.6,54.25))
  else:
   for i,j in enumerate(H['C']):
    h='A' if j in H['A'] else 'B'
    token(bitx(j),1231,h,X if h=='A' else Y,p(55.1+.44*i,55.95+.44*i),36)
   htext(1360,'필터는 통과했지만',41,G,a=p(56.7,57.8))
   htext(1450,'실제로 넣은 값은 A와 B뿐',43,light,a=p(57.8,59.6))
def powtext(x,y,base,exp,col=light,n=56,a=1):
 e=round(n*.68)
 w=font(n,3).getlength(base);v=font(e,3).getlength(exp)
 txt(x-v/2,y,base,n,col,3,a);txt(x+w/2+2,y-n*.55,exp,e,col,3,a)
def prob(t):
 header('04    /    PROBABILITY','거짓 양성은 얼마나 생길까?' if t<67 else '한 칸을 피할 확률' if t<76.1 else '끝까지 0으로 남을 확률' if t<85.4 else '조회한 칸이 모두 1일 확률')
 if t<67:
  for j in range(3):
   x=bitx(H['C'][j]);z=O+(j-1)*260
   a=p(62.23,64)
   flow((x,975),(z,615),G,a,.85)
   token(z,549,'1',G,a,55)
  bits(1050,written,{j:G for j in H['C']})
  htext(784,'세 칸이 우연히 모두 1',45,light,a=p(64,65))
  htext(1360,'칸 하나부터 살펴보자',46,Y,a=p(65,66.6))
  return
 shift=p(67,68.3)
 y=ler(1050,645,shift)
 k=6
 brace(y+157,880,M,'m')
 if t<76.1:
  bits(y,set(),{k:G})
  v=p(68.4,70.4)
  for j in range(1,11):
   x=bitx(j)
   flow((O,410),(x,y-75),G if j==k else X,v,.8 if j==k else .48,3)
   if j!=k:dot((x,y-71),7,X,p(71.4,73.4))
  token(O,358,'h',Y,shift,41)
  htext(986,'6번 칸이 선택될 확률',39,G,323,a=p(69,70.5))
  eq(985,'1 / m',53,G,784,p(69,70.5))
  htext(1150,'6번 칸을 피할 확률',39,X,323,a=p(71.4,72.8))
  eq(1149,'1 − 1 / m',52,X,784,p(73,74.8))
  eq(1361,'m = 10     →     9 / 10',47,light,a=p(74.2,75.4))
  return
 if t<85.4:
  progress=12*p(76.2,82.1)
  count=int(progress)
  choices=[1,4,3,7,8,8,10,9,2,5,2,10]
  bits(y,set(choices[:count]),{k:G})
  for j in range(12):
   x=O+65*(j-5.5)
   dot((x,400),16,X if j<count else D)
   flow((x,423),(bitx(choices[j]),565),X,clamp(progress-j),.48,2.4)
  htext(322,'예시   n = 4,   k = 3',33,M,a=p(76.1,76.8))
  htext(936,'데이터 n개',39,X,276)
  txt(O,936,'×',42,M,1)
  htext(936,'해시 함수 k개',39,Y,757,a=p(77,78.5))
  htext(1070,'독립적인 선택  nk회',42,M,a=p(78.7,80.4))
  powtext(O,1247,'P(0) = (1 − 1/m)','nk',light,62,p(80,82.6))
  txt(O,1402,'한 번도 선택되지 않음',39,G,0,p(82.6,84.6))
  return
 # For the new query, emphasize the k tested positions rather than the whole table.
 bits(y,written,{j:G for j in H['C']})
 for j,pos in enumerate(H['C']):
  x=bitx(pos)
  flow((x,558),(x,433),G,p(87.6+.3*j,88.5+.3*j))
  token(x,393,'1',G,p(87.7+.3*j,88.6+.3*j),35)
 powtext(O,974,'P(1) = 1 − (1 − 1/m)','nk',Y,56,p(85.4,86.9))
 htext(1140,'조회한 k개 위치가 모두 1',39,M,a=p(87.4,88.6))
 powtext(O,1292,'P(FP) ≈ P(1)','k',G,66,p(88,89.9))
 htext(1431,'조회 위치의 상태를 독립으로 근사',33,M,a=p(89.5,90.8))
def fill(k,b=10):return 1-exp(-k/b)
def falsepos(k,b=10):return fill(k,b)**k
order=np.random.default_rng(120).permutation(200)
def matrix(y,f,mark=(),a=1):
 for j in range(200):
  x=O+(j%20-9.5)*42;z=y+(j//20-4.5)*42
  on=clamp(200*f-int(order[j]))
  box(x,z,32,32,D,.68*a)
  if on:box(x,z,32,32,Y,on*a)
  if j in mark:rect(x,z,39,39,G,a,.14,4,4)
def more(t):
 header('05    /    HASH COUNT','해시 함수가 많을수록 좋을까?' if t<97.35 else '더 많이 확인하지만' if t<101.65 else '더 많이 채워진다' if t<105.8 else '모든 칸이 1이 된다면?')
 k=3+round(9*p(97.45,101.42))
 full=p(105.85,108.25)
 f=ler(fill(3),fill(12),p(101.65,105.65))*(1-full)+full
 mark=[48,91,152,114,147,12,101,191,38,75,189,88][:k]
 if t>=108.25:mark=[(j+int(t*1.75)*23)%200 for j in mark]
 matrix(846,f,mark)
 if t<97.35:
  powtext(O,438,'P(FP) ≈ P(1)','k',G,66)
  htext(1251,'k를 늘리면',43,M)
  htext(1390,'오류 확률은 계속 줄어들까?',49,light,a=p(93,96.4))
 elif t<108.25:
  for j in range(12):
   x=O+(j-5.5)*69
   dot((x,452),20,G if j<k else D)
  txt(O,1323,'조회 위치',41,G,0,1)
  txt(O,1425,f'{k}개 확인',55,light)
  htext(565,'기록할 때도 더 많은 칸을 선택',37,Y,a=p(101.8,103.1))
 else:
  htext(466,'전부 1인 극단적인 경우',42,light)
  htext(1240,'어떤 값도 걸러내지 못한다',45,G,a=p(108.45,109.85))
  htext(1395,'거짓 양성 확률  100%',51,light,a=p(109.8,111))
def graph(t):
 k0=10*log(2)
 header('06    /    OPTIMUM','거짓 양성 확률의 변화' if t<121.901 else '가장 낮은 지점은?' if t<126.251 else '최적의 해시 함수 개수')
 htext(357,'데이터 하나당 10비트',40,M)
 x=lambda k:108+43*k
 y=lambda v:1098-v*6120
 k=1+(k0-1)*p(116.851,119.28)+(19-k0)*p(119.28,121.84)-(19-k0)*p(122,124.3)
 for j in range(0,11,2):
  yy=y(j/100)
  ln((151,yy),(933,yy),D,2,.75)
  txt(91,yy,f'{j}%',31,M,2)
 for j in [1,4,7,10,13,16,19]:
  xx=x(j);ln((xx,485),(xx,1098),D,1,.63)
  txt(xx,1142,str(j),32,G if j==7 else M,2)
 txt(971,1098,'k',40,M,3)
 bound=1+18*p(113.4,116.75)
 if bound>1:
  curve=[(x(j),y(falsepos(j))) for j in np.linspace(1,bound,340)]
  path(curve+[(x(bound),1098),(151,1098)],X,1,.08,True)
  path(curve,X,6)
  for j in range(1,int(bound)+1):dot((x(j),y(falsepos(j))),6,X)
 point((x(k),y(falsepos(k))),G,13)
 if t>118.2:
  circle((x(k0),y(falsepos(k0))),27+9*p(122.5,124.3),G,3,p(119,119.5))
 if t<116.851:
  htext(1285,'가로축   해시 함수의 개수 k',39,Y)
  powtext(O,1415,'P(FP) ≈ (1 − exp(−k/10))','k',light,46,p(112.3,114.8))
 elif t<124.3:
  eq(1305,f'k = {k:.2f}',55,G)
  txt(O,1417,f'{falsepos(k)*100:.2f}%',60,light,1)
 else:
  eq(1287,'k* = (m / n) ln 2',60,G,a=p(124.3,125.2))
  htext(1416,'지수 근사에서 k를 연속값으로 계산',35,M,a=p(124.6,125.95))
def half(t):
 header('06    /    OPTIMUM','최적값을 대입하면' if t<130.601 else '절반이 채워지는 순간')
 eq(369,'k* = (m / n) ln 2',55,G)
 powtext(O,536,'P(1) ≈ 1 − e','−nk / m',light,59)
 powtext(O,692,'= 1 − e','−ln 2',Y,61,p(127.15,129.1))
 eq(835,'= 1 − 1/2 = 1/2',60,G,a=p(130.6,133.1))
 v=p(130.8,134.6)
 matrix(1167,.5*v,(),p(128.7,130.8))
 htext(1453,'기대 점유율  50%',45,Y,a=p(134,135.6))
 if t>135.6:
  for j in range(200):
   if order[j]<100:
    x=O+(j%20-9.5)*42;z=1167+(j//20-4.5)*42
    box(x,z,32,32,light,.64*max(0,1-abs(x-1080*p(135.6,139.55))/138))

def numbers(t):
 header('07    /    SPACE','100만 개를 확인하려면?' if t<146.85 else '얼마나 많은 공간이 필요할까?')
 for j,(name,value,col,time) in enumerate([('데이터', '1,000,000 개',W,139.95),('한 개당','10 비트',Y,141.9),('해시 함수','7 개',G,145.3)]):
  y=409+123*j;a=p(time,time+.91)
  txt(263,y,name,40,M,0,a)
  txt(702,y,value,52,col,0,a)
  ln((131,y+62),(904,y+62),D,2,a)
 if t<146.85:
  box(O,1152,900,600,B,1)
  eq(930,'10 ln 2  ≈  6.93',65,light,a=p(143,144.75))
  for j in range(7):dot((O+99*(j-3),1144),25,G,p(144.2+.26*j,144.71+.26*j))
  htext(1352,'가장 가까운 정수는 7',45,G,a=p(145.45,146.37))
 else:
  powtext(O,850,'P(FP) ≈ (1 − exp(−0.7))','7',M,50)
  htext(990,'거짓 양성 확률   0.82%',54,G,a=p(147.6,149.31))
  htext(1166,'10,000,000 비트 ÷ 8',45,M,a=p(149.7,151.19))
  htext(1314,'1.25 MB',88,Y,k=1,a=p(151.26,152.98))
  htext(1444,'비트 배열의 크기',35,M,a=p(152.5,153.52))
def database(x,y,col,a):
 for i in [2,1,0]:
  z=y-50+50*i
  box(x,z,248,48,B,1)
  for s in [-1,1]:ln((x+s*124,z-24),(x+s*124,z+24),col,3,a)
  c.save();c.translate(x,z+24);c.scale(1,.21);circle((0,0),124,col,7,a,0,pi);c.restore()
 c.save();c.translate(x,y-74);c.scale(1,.21);dot((0,0),124,col,a*.18);circle((0,0),124,col,7,a);c.restore()
def lookup(t):
 header('08    /    DATABASE','블룸 필터' if t<156.45 else '디스크를 읽기 전에' if t<162 else '바로 제외할 수 있는 D' if t<165.65 else '실제 조회가 필요한 C')
 if t<156.45:
  htext(529,'Bloom Filter',82,light,k=1)
  bits(867,written,{j:G for j in H['C']})
  htext(1220,'존재 여부를 빠르게 검사',49,Y,a=p(154.1,155.68))
  return
 key='D' if t<165.65 else 'C';is_d=key=='D';col=warm if is_d else G
 a=p(157,158.9) if is_d else p(165.65,166.16)
 token(O,397,key,col,a,51)
 for j in H[key]:flow((O,457),(bitx(j),602),col,a,a)
 bits(672,written,{j:(G if j in written else warm) for j in H[key]})
 txt(O,876,'블룸 필터',41,Y)
 database(755,1228,M,.55 if is_d else 1)
 txt(755,1418,'데이터베이스',38,M)
 if is_d:
  flow((O,932),(287,1158),warm,p(161.4,162.99))
  txt(287,1216,'확실히 없음',45,warm,0,p(162,163.3))
  txt(287,1353,'조회 생략',47,light,0,p(163.2,164.83))
  if t>159.5:circle((bitx(6),672),65,warm,4,p(159.5,161.6))
 else:
  flow((O,932),(755,1084),G,p(166,168))
  txt(295,1108,'있을 수 있음',43,G,0,p(165.85,166.88))
  txt(295,1235,'원본 확인',42,W,0,p(166.89,167.95))
  txt(295,1365,'C는 없음',45,warm,0,p(167.9,168.94))
def ending(t):
 header('08    /    BLOOM FILTER','저장 공간과 오류의 관계')
 htext(390,'데이터 100만 개',44,M)
 # Show discrete integer choices, each close to the continuous optimum.
 for j,(b,k) in enumerate([(5,3),(10,7),(15,10)]):
  y=719+246*j
  a=p(169.45+2.28*j,170.55+2.28*j)
  txt(230,y,f'{b}비트',45,Y,0,a)
  txt(230,y+75,f'k = {k}',35,M,3,a)
  txt(778,y,f'{100*falsepos(k,b):.2f}%',50,G,1,a)
  ln((130,y+138),(910,y+138),D,2,a)
  for i in range(b):
   box(368+15*i,y+25,10,73,Y,a*clamp((t-169.7-2.28*j)*9-i))
 htext(560,'한 개당',37,Y,230);htext(560,'거짓 양성 확률',37,G,778)
 rect(O,996,858,200,Y,p(176,177.75),.04,18,3)
 htext(1440,'10비트씩 배정하면 총 1.25 MB',42,light,a=p(176.4,178.1))
def draw(t):
 ink(B);c.paint()
 if t<13.35:opening(t)
 elif t<62.2:demo(t)

 elif t<91.8:prob(t)
 elif t<111.8:more(t)
 elif t<126.251:graph(t)
 elif t<139.951:half(t)
 elif t<153.951:numbers(t)
 elif t<169.351:lookup(t)
 else:ending(t)
def frame(t):
 clock.set_value(t)
 for cut in [13.35,36.05,48.3,62.2,67,76.1,85.4,91.8,111.8,126.251,139.951,153.951,156.45,165.65,169.351]:
  if cut<=t<cut+.28:
   clock.set_value(cut-.001);draw(cut-.001);clock.set_value(t)
   c.push_group();draw(t);c.pop_group_to_source();c.paint_with_alpha(p(cut,cut+.28))
   break
 else:draw(t)
 ln((85,1543),(959,1543),D,2)
 for a,b,s in subs:
  if a<=round(t*1000,4)<b:
   lines=s.splitlines()
   for j,l in enumerate(lines):htext(1662+(j-(len(lines)-1)/2)*68,l,48,W,502)
   break
 c.get_target().flush()
def check(times):
 im=Image.new('RGB',(4*279,496*ceil(len(times)/4)))
 for j,t in enumerate(times):
  frame(t)
  im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((279,496)),(279*(j%4),496*(j//4)))
 im.save(work/'preview.jpg',quality=95)
class BloomShort:
 def render(self):
  import runpy
  runpy.run_path(str(here/'prepare.py'),run_name='__main__')
  silent=work/'silent.mp4'
  with av.open(str(silent),'w') as dst:
   st=dst.add_stream('h264_nvenc',rate=30)
   st.width=1080;st.height=1920;st.pix_fmt='yuv420p'
   st.options={'preset':'p5','rc':'vbr','cq':'15','b':'0','bf':'0'}
   st.codec_context.max_b_frames=0
   conv=av.video.reformatter.VideoReformatter()
   for index in range(5367):
    frame((index+.5)/30)
    pic=conv.reformat(av.VideoFrame.from_numpy_buffer(buf,format='bgra'),format='yuv420p')
    pic.pts=index
    for packet in st.encode(pic):dst.mux(packet)
    if index%900==0:print(index,flush=True)
   for packet in st.encode():dst.mux(packet)
  subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(silent),'-i',str(root/'exports/확률_저장.mp3'),
    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(root/'exports/bloom01.mp4')],check=True)
if __name__=='__main__':
 if '--check' in sys.argv:check(list(map(float,sys.argv[2:])))
 elif '--preview' in sys.argv:check([4.8,10.7,16,22,28.6,31.8,45,58,74.9,84,90.9,103,110,119.4,125.8,138,153.7,165,169,178])
 else:BloomShort().render()






