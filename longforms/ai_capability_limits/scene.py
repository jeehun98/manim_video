from prepare import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import *
import numpy as np
from manim import VMobject, smooth
W='#f2efe3';G='#edc181';A='#63d8cd';B='#8cb9ed';L='#9bafc4';F='#38536c';N='#0b1626';P='#12253a'
S=1.5
def pt(x,y):return round(S*x),round(S*y)
def line(points,c=F,w=2):d.line([pt(*p) for p in points],fill=c,width=max(1,round(w*S)),joint='curve')
def dot(x,y,r,c,fill=None,w=2):d.ellipse([pt(x-r,y-r),pt(x+r,y+r)],fill,c,max(1,round(w*S)))
def box(x,y,u,v,c=F,fill=None,r=9):d.rounded_rectangle([pt(x,y),pt(u,v)],int(r*S),fill,c,round(S))
@lru_cache(None)
def font(z,b):return ImageFont.truetype('C:/Windows/Fonts/'+['malgun','malgunbd','cambriai','segoeui'][b]+'.ttf',round(z*S))
def txt(x,y,s,z=23,c=W,b=0,anchor='mm',limit=1120):
 if b in (0,1):s=s.replace('−','-').replace('p¹⁰','p^10')
 f=font(z,b)
 if f.getlength(s)>limit*S:f=font(int(z*limit*S/f.getlength(s)),b)
 d.text(pt(x,y),s,font=f,fill=c,anchor=anchor)
def arrow(x,y,u,v,c=L):
 line([(x,y),(u,v)],c,2);a=atan2(v-y,u-x)
 for e in (-.5,.5):line([(u,v),(u-12*cos(a+e),v-12*sin(a+e))],c)
def poly(x,y,r,t):return x+r*cos(t),y+r*sin(t)
def arc(x,y,r,a,b,c,w=3):line([poly(x,y,r,a+(b-a)*i/90) for i in range(91)],c,w)
@lru_cache(None)
def curve(points):
 m=VMobject().set_points_smoothly([np.array([x,y,0.]) for x,y in points])
 return [tuple(m.point_from_proportion(j/150)[:2]) for j in range(151)]
def cap(s):
 f=font(28,0)
 if f.getlength(s)<1110*S:return [s]
 cuts=[i for i,c in enumerate(s) if c==' ']
 j=min(cuts,key=lambda j:abs(f.getlength(s[:j])-f.getlength(s[j+1:])))
 return [s[:j],s[j+1:]]
@lru_cache(3)
def base(i,scale):
 global d
 x=cues[i-1];c=x['c'];n=max(j for j in shots if j<=i);k,t,l=shots[n]
 im=Image.new('RGB',pt(1280,720),N);d=ImageDraw.Draw(im)
 txt(68,40,f'0{c}    /    '+names[c],18,A,1,'lm')
 txt(1212,40,'인간은 인공지능의 능력을 어디까지 인식할 수 있을까?',16,L,0,'rm')
 line([(68,72),(1212,72)],F,1);line([(68,72),(68+1144*(i/120),72)],A,2)
 txt(640,121,t,36,W,1)
 line([(68,599),(1212,599)],F,1)
 lines=cap(x['s'])
 for j,s in enumerate(lines):txt(640,652+(j-(len(lines)-1)/2)*42,s,28,W,0,limit=1160)
 return im
def frame(i,p,scale=1.5):
 global d,S
 S=scale;n=max(j for j in shots if j<=i);k,t,l=shots[n];labels=l.split(' / ')
 im=base(i,S).copy();d=ImageDraw.Draw(im)
 q=smooth(min(1,p*1.6));h=i-n+p;g=2*pi*h;cx=640;cy=367
 if k=='pen':
  path=curve(((202,400),(246,323),(281,394),(324,314),(365,387),(407,302),(443,384),(493,352)))
  j=min(150,int(150*p));x,y=path[j]
  for a in range(5):line([(126,290+a*40),(594,290+a*40)],F,1)
  line(path[:j+1],A,4);line([(x,y),(x+83,y-122)],G,16);line([(x,y),(x+15,y-22)],W,6)
  dot(x+62,y-89,22,W,P);line([(x+62,y-89),(x+133,y-62),(x+170,y-10)],L,7)
  for u,v in [(133,-62),(170,-10)]:dot(x+u,y+v,8,A,N)
  for a in range(125):
   r=3+abs(sin(a*.2+g)*cos(a*.57))*22;line([(132+a*3.7,504-r),(132+a*3.7,504+r)],A if a/125<p else F,2)
  txt(360,551,'필기 신호   ·   개념도',17,L)
  arrow(700,369,785,369,G)
  for j,s in enumerate(labels):
   y=277+92*j;box(821,y-32,1137,y+32,A if j==int(h*3)%3 else F,P);txt(979,y,s,23,W,1)
 elif k in ('net','vector','flow','routes'):
  xs=[260,640,1020];cols=[A,G,B];a=min(2,int(p*3)) if n not in (81,84) else min(2,i-n)
  if k=='net':
   layers=[[(220+j*210,355+(b-(m-1)/2)*48) for b in range(m)] for j,m in enumerate([3,5,7,5,3])]
   for j in range(4):
    for u in layers[j]:
     for v in layers[j+1]:line([u,v],F,1)
    u=layers[j][i%len(layers[j])];v=layers[j+1][i%len(layers[j+1])]
    line([u,v],A if p*4>=j else F,3)
   for j,row in enumerate(layers):
    for x,y in row:dot(x,y,11,G if j==2 else A,P,3)
  elif k=='routes':
   for j,c in enumerate(cols):
    path=curve(((232,357),(440,357+(j-1)*90),(790,357+(j-1)*123),(1048,357)))
    line(path,F);line(path[:int(150*q)+1],c,4)
    txt(640,322+(j-1)*122,['A','B','C'][j] if n==37 else ['계산','출력','설명'][j],20,c,1)
   for x,s in [(220,'x'),(1060,'y')]:dot(x,357,42,W,P);txt(x,355,s,39,W,2)
  elif k=='vector':
   for j in range(12):
    r=98*sin(j*2.3+.4*h)
    box(135+22*j,min(350,350-r),151+22*j,max(350,350-r),A if r>0 else B,A if r>0 else B,3)
   arrow(426,350,527,350);arrow(754,350,850,350)
   for j in range(5):line([(558,276+j*34),(718,276+(4-j)*34)],G,3)
   dot(1018,350,77,B,P);txt(1018,350,'?' if n!=68 else 'Δy',48,B,2)
  else:
   for j,x in enumerate(xs):
    if j<2:arrow(x+107,350,x+270,350,G if j==a else F)
    dot(x,350,89,cols[j] if j==a else F,P,3)
    for b in range(3+j):
     u=2*pi*b/(3+j)+.45*h;v=u+2*pi/(3+j)
     line([poly(x,350,47,u),poly(x,350,47,v)],cols[j],3);dot(*poly(x,350,47,u),6,cols[j],cols[j])
   if n==81:txt(450,301,'D AI',22,G,2);txt(830,301,'D Human',22,G,2)
  for j,s in enumerate(labels):txt(xs[j],544,s,24,cols[j],1)
 elif k=='gpu':
  for j in range(8):
   for z in range(6):
    x=206+j*41;y=218+z*41;box(x,y,x+32,y+32,F,A if (j+z+int(h*12))%7<2 else P,3)
  for j in range(5):
   y=236+j*51;box(805,y-16,1063,y+16,F,P,4);arrow(570,y,766,y,F);dot(580+170*((p*3+j/5)%1),y,5,G,G)
  txt(365,523,'연산 처리량   ·   FLOP/s',24,A,1);txt(929,523,'메모리 대역폭   ·   GB/s',24,G,1)
 elif k in ('roof','graph'):
  roof=k=='roof';x=159;y=502
  for j in range(6):
   line([(x,y-57*j),(739,y-57*j)],F,1)
   if not roof:txt(x-16,y-57*j,f'{20*j}%',16,L,3,'rm')
  arrow(x,y,x,191);arrow(x,y,765,y)
  txt(160,176,'성능' if roof else '기대 정확도',17,L,1,'lm')
  txt(455,554,'연산 집약도  ·  FLOP/byte' if roof else '글자 하나를 맞힐 확률  p',19,L)
  for e,c in ([(1,A)] if roof else [(1,A),(10,G)]):
   f=lambda a:min(.9,a*1.8) if roof else a**e
   line([(x+580*j/200,y-285*f(j/200)) for j in range(201)],c,4)
   v=.8+.19*q if i==29 else .05+.94*p
   dot(x+580*v,y-285*f(v),7,c,c)
  if roof:
   txt(981,304,'P ≤ min(Pₘₐₓ, B × I)',31,G,2);txt(981,379,'대역폭 제한  →  연산 제한',21,W)
  else:
   for j,(e,c) in enumerate([(1,A),(10,G)]):
    txt(986,233+139*j,['문자 단위   p','전체 일치   p¹⁰'][j],21,c,1);txt(986,286+139*j,f'{100*v**e:.2f}%',40,W,3)
   txt(985,518,'독립 시행 가정' if n==29 else l,17,L)
 elif k=='chars':
  for j,s in enumerate('ALGORITHMS'):
   x=209+j*96;box(x-39,235,x+39,335,A if j<=h*10 else F,P)
   if j<=h*10:txt(x,282,s,43,W,3)
  txt(640,416,'p = 0.80' if i<=26 else '0.8¹⁰  ≈  10.74%',50,G,2)
  txt(640,508,'글자별 정확도' if i<=26 else '10개 모두 일치   ·   독립 시행 가정',22,L)
 elif k in ('clock','wave'):
  x=371;y=367;r=149;dot(x,y,r,F)
  for j in range(12):
   a=j*pi/6-pi/2;txt(*poly(x,y,r+29,a),str(j),20,W,3);dot(*poly(x,y,r,a),4,L,L)
  a=-pi;b=a+5*pi/6*q
  arc(x,y,r,a,b,G,5);arrow(x,y,*poly(x,y,r,a),A);arrow(x,y,*poly(x,y,r,b),G);dot(x,y,6,W,W)
  if k=='clock':
   txt(887,305,'(a + b) mod m' if n==40 else '(9 + 5) mod 12',43,W,2);txt(887,399,'나머지 예측' if n==40 else '14 − 12 = 2',37,G,3);txt(887,495,l,19,L)
  else:
   for j,c in enumerate([A,G]):line([(640+z,309+64*sin(z/62+b+j*pi/2)) for z in range(500)],c,3)
   txt(890,442,'cos(a + b) = cos a cos b − sin a sin b',25,W,2);txt(890,518,l,17,L)
 elif k=='board':
  for j in range(9):
   line([(182+44*j,194),(182+44*j,546)],F);line([(182,194+44*j),(534,194+44*j)],F)
  for j,(u,v) in enumerate([(3,3),(4,4),(3,4),(4,3),(2,3)]):
   if j==4 and p<.45:continue
   c=W if j==1 or j==0 and p<.45 else N;dot(204+44*u,216+44*v,17,L,c)
  for u,v in ([(2,3),(3,2),(4,5),(5,4)] if p<.45 else [(2,2),(4,2),(2,4)]):dot(204+44*u,216+44*v,7,A,A)
  txt(868,294,'수순  →  다음 수' if n==48 else '내부 표현  →  각 칸의 상태',29,W,1)
  txt(868,376,'가능한 다음 수' if i<51 else '내부 개입  →  예측 변화',23,A);txt(868,476,'오델로   ·   규칙을 보여 주는 예시',18,L)
 elif k=='xor':
  x=372;y=372
  arrow(175,y,570,y);arrow(x,563,x,182)
  if n==59:
   a=-.9+1.9*p;line([poly(x,y,185,a),poly(x,y,-185,a)],W,3)
  for u in [-1,1]:
   for v in [-1,1]:
    xx=x+u*108;yy=y-v*108;c=G if u==v else A
    dot(xx,yy,18,c,c);txt(xx,yy-39,f'({u}, {v})' if n!=62 else ('+1' if u==v else '−1'),19,c,1)
  txt(870,274,l,26,W,1)
  txt(870,363,['x = ±1,  y = ±1','ax + by + c = 0','f(x, y) = xy'][[57,59,62].index(n)],39,G,2)
  txt(870,465,['마주 보는 두 점이 같은 종류','직선 하나로 완전 분리 불가','양수와 음수로 완전 분리'][[57,59,62].index(n)],21,L)
 elif k=='proj':
  a=0 if i==70 else pi/2*q;u=cos(a);v=sin(a)
  line([(638-190*u,368-190*v),(638+190*u,368+190*v)],L,2)
  for j,c in enumerate([G,A]):
   x=638;y=245+j*246;t=(y-368)*v
   xx=638+t*u;yy=368+t*v
   line([(x,y),(xx,yy)],c);dot(x,y,13,c,N);dot(x+(xx-x)*q,y+(yy-y)*q,8,c,c)
  txt(289,288,'원래 표현',22,L);txt(289,349,'(0, 1)',28,G,2);txt(289,407,'(0, −1)',28,A,2)
  txt(996,339,'투영값',22,L);txt(996,394,f'{v:.2f}   /   {(-v):.2f}',31,W,3)
 elif k=='bike':
  for x in [264,554]:
   dot(x,428,89,L,N,4)
   for j in range(12):line([(x,428),poly(x,428,86,g+j*pi/6)],F,1)
  line([(264,428),(383,428),(508,316),(344,316),(264,428),(383,428),(337,294)],A,6);line([(554,428),(490,275),(527,275)],G,6)
  dot(383,428,24,W);z=10*sin(g);line([(347,290),(425+z,215),(490,275)],W,9);dot(435+z,189,20,W,P)
  line([(347,290),(426,349),poly(383,428,24,g)],G,8)
  txt(909,302,'균형을 잡는 일',29,A,1);txt(909,365,'≠',38,L);txt(909,434,'운동을 설명하는 일',29,G,1)
 elif k=='scope':
  for j,s in enumerate(labels):
   y=243+j*121;c=[A,G,B][j];active=i>=98+j
   if active:
    txt(187,y,f'0{j+1}',37,c,3);line([(241,y),(298,y)],c);txt(329,y,s,26,W,1,'lm')
   else:txt(187,y,'?',35,L)
   for b in range(8):
    x=811+b*40;dot(x,y,8,c if active else F,c if active and j==0 else N)
  if i==101:dot(811,364-121*q,9,G,G)
 elif k=='paper':
  if n==105:
   txt(640,310,'“내가 지금까지 했던 질문 중',37,W,1);txt(640,379,'가장 바보 같은 질문은 뭐야?”',37,G,1)
   line([(311,449),(311+658*q,449)],A)
  else:
   box(436,187,844,559,L,'#dfdfd6');txt(640,232,'평 가 문 항',22,N,1)
   for j in range(3):
    y=279+88*j;txt(476,y,str(j+1),18,N,1)
    line([(506,y),(791,y)],F,3);line([(506,y+27),(506+227*min(1,max(0,p*4-j)),y+27)],'#197770',4)
   txt(255,304,labels[0],28,G,1);arrow(327,304,426,280,G)
   txt(1029,428,labels[1],28,A,1);arrow(951,428,854,396,A)
 elif k=='eye':
  x=640;y=344
  for j in range(32):
   a=j*pi/16+.13*h;r=97+12*sin(j*3+.8*h)
   line([poly(x,y,52,a),poly(x,y,r,a+.16)],A if j%3 else G,2)
  for sign in [-1,1]:line(curve(((299,y),(468,y+sign*99),(640,y+sign*130),(812,y+sign*99),(981,y))),L,3)
  dot(x,y,114,B);dot(x,y,50,A,N);dot(x-19,y-19,8,W,W)
  txt(640,529,l,26,G,1)
  if n==115:txt(640,572,'니체   ·   『선악의 저편』  §146',17,L)
 return im

