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
 colors=dict(A=B,B=G,C=M)
 letters='ABC'
 profiles=['ABC','BCA','CAB']
 def token(p,s,r=.35,dim=False):
  c=grid if dim else colors[s]
  mark(p,c,r);label(p,s,S if dim else bg,int(74*r))
 def rule(y):line((-3.55,y),(3.55,y),grid,.025)
 def rank(y,order,left,pair='',n=3):
  txt(left,y,S,23,-2.6)
  for i,s in enumerate(order):
   x=-.92+1.43*i
   if i<n:
    token(x+y*1j,s,.342,bool(pair and s not in pair))
    if i:txt('>',y,S,25,x-.715)
  if pair:
   s=min(pair,key=order.index)
   txt(s,y,colors[s],31,3.12)
 def cycle(y,times,rad=1.81):
  pts=[y*1j+rad*unit(pi/2-i*2*pi/3) for i in range(3)]
  for i,a in enumerate(times):
   p,q=pts[i],pts[(i+1)%3]
   u=(q-p)/abs(q-p);h=E(a,.83)
   if not h:continue
   start=p+.48*u
   arr(start,start+(q-p-.96*u)*h,colors[letters[i]],.06)
   if h==1:label((p+q)/2+.42j*u,'2 : 1',W,23)
  for p,s in zip(pts,letters):token(p,s,.405)
 def compact(x,y,order,r=.30):
  for j,s in enumerate(order):token(x+(j-1)*r*3.15+1j*y,s,r)
 title=state([(0,'세 사람의 선택'),(4,'모두에게 공평한 투표?'),(12,'세 사람, 세 가지 순위'),(26,'두 후보씩 다수결'),(36,'그렇다면 A와 C는?'),(41,'다수결이 만든 순환'),(48,'콩도르세의 역설'),(51,'순위에 점수를 준다면?'),(55,'보르다 점수법'),(63,'다섯 명의 선택'),(71,'후보별 점수 합산'),(76,'C의 위치만 바꾸면?'),(82,'바뀐 점수'),(86,'A와 B의 순위가 뒤집혔다'),(92,'제3의 후보가 미친 영향'),(97,'순위를 합치는 함수'),(106,'집단 순위의 조건'),(116,'조건을 모두 만족하려면?'),(124,'애로의 불가능성 정리'),(127,'어떤 조건을 우선할까?'),(138,'유권자를 바꿔 보면?'),(143,'AI 모델의 순위를 정한다면'),(154,'세 기준을 하나로 합치면'),(164,'일관된 입력, 순환하는 결과')])
 txt(title,6.28,W,36)
 rule(5.66);line((-3.55,5.66),(-3.55+7.1*t/171,5.66),G)
 _,_,s=caps[bisect.bisect_right(capstarts,f)-1]
 if len(s)>16:
  j=min((i for i,c in enumerate(s) if c==' '),key=lambda i:abs(i-len(s)/2)+(2 if s[i+1:i+2] in ['수','것'] else 0))
  s=s[:j]+'\n'+s[j+1:]
 txt(s,-5.86,W,29,-.14)
 if t<12:
  for j,s in enumerate(letters):
   x=2.35*(j-1);y=4.33
   txt(f'{j+1}번 유권자',y,S,22,x)
   z=x+3.02j
   token(z,s,.49)
   h=E(.45+j*.52,1.4)
   path([z-.65j,.45j],grid)
   mark((z-.65j)*(1-h)+.45j*h,colors[s],.108)
  txt('집단의 선택',-.33,W,33)
  if t<4:txt('?',-2.13,G,60)
  else:
   for j,(word,c) in enumerate([('만장일치',B),('일관성',G),('비독재',M)]):
    if t>4+j*1.35:txt(word,-1.83,c,25,(j-1)*2.48)
   if t>=7:txt('모든 순위 허용   ·   제3 후보와 독립',-2.77,S,24)
   if t>=8:txt('모든 조건을 동시에?',-3.88,W,30)
 elif t<51 or t>=138:
  ai=t>=138
  pair=state([(0,''),(26,'AB'),(33,'BC'),(36,'AC'),(41,''),(150,'AB'),(151.3,'BC'),(152.6,'AC'),(154,'')])
  for i,order in enumerate(profiles):
   n=3 if ai else sum(t>=17+i*2.88+k*.71 for k in range(3))
   name=['정확도','연산 속도','메모리 효율'][i] if t>=143+i*1.66 else f'{i+1}번'
   rank(4.4-i*1.16,order,name,pair,n)
  rule(1.28)
  if t<26:
   txt('왼쪽일수록 선호',.39,S,27)
   if t<17:compact(0,-1.75,'ABC',.59)
   else:
    i=min(2,int((t-17)/2.88))
    txt(str(i+1)+'번 유권자',-1.15,W,29)
    compact(0,-2.71,profiles[i],.48)
  elif 138<=t<150:
   txt('유권자  →  평가 기준',.28,W,29)
   compact(0,-1.41,'ABC',.51)
   txt('세 AI 모델  ·  가상 순위',-3.21,M,29)
  else:
   times=[150.1,151.45,152.85] if ai else [31.1,34.45,39.15]
   cycle(-1.45,times,1.65)
   if pair:
    txt(pair[0]+' vs '+pair[1],-1.74,W,23)
   if 36<=t<39.15:txt('A > C ?',-3.98,S,26)
   if 41<=t<51 or t>=154:
    txt('승 → 패',-1.53,S,19)
    if 41<=t<48 or 154<=t<164:
     j=int((t-(154 if ai else 41))/1.6)%3
     z=-1.45j+1.65*unit(pi/2-j*2*pi/3)
     arc(z,.5,c=W,w=.025)
    txt('A > B > C > A' if t<164 else '집단 순위는 순환할 수 있다',-3.98,G,28)
 elif t<97:
  if t<63:
   for j,s in enumerate(letters):
    x=(j-1)*2.36
    txt(str(j+1)+'위',4.42,S,27,x)
    token(x+3.02j,s,.51)
    if t>=55+1.65*j:
     txt(str(2-j)+'점',1.46,colors[s],36,x)
     for k in range(2-j):mark(x+(k-(1-j)/2)*.47+.47j,colors[s],.137)
   rule(-.32)
   txt('순위별 점수',-1.51,W,30)
   if t>=60:txt('후보마다 모든 표의 점수를 합산',-3.03,G,28)
  else:
   for j in range(3):txt(str(2-j)+'점',4.93,S,23,-1.05+1.54*j)
   for i,(count,old,new) in enumerate([(3,'ACB','ABC'),(2,'BAC','BCA')]):
    if t<63+i*4:continue
    y=3.81-i*1.57
    txt(str(count)+'명',y,W,29,-2.81)
    h=E(78.4+i*1.38,1.3)
    for c in old:
     a=old.index(c);b=new.index(c)
     dy=(.45 if c=='C' else -.45)*math.sin(pi*h) if a!=b else 0
     token(-1.05+1.54*(a+(b-a)*h)+(y+dy)*1j,c,.355)
    if t>=76:txt(['A>B','B>A'][i],y,S,20,3.14)
   rule(1.37)
   if t<71:
    txt('한 표의 총점은 3점',.19,S,28)
    txt('5 × 3 = 15',-1.21,W,36)
    txt('3명은 A > B' if t<67 else '3명은 A > B    ·    2명은 B > A',-2.81,M,25)
   else:
    for i,c in enumerate(letters):
     y=.62-i*1.25
     token(-3.08+y*1j,c,.308)
     before=[8,4,3][i];after=[6,7,2][i]
     h=E(82+i*1.05,.6)
     value=(before+(after-before)*h)*E(71+i*1.24,1)
     for k in range(8):
      x=-2.44+.49*k
      line((x,y),(x+.422,y),grid,.31)
      if value>k:line((x,y),(x+.422*min(1,value-k),y),colors[c],.31)
     if t<76:txt(['6 + 2','0 + 4','3 + 0'][i],y,S,21,2.14)
     if 76<=t<82:txt('변경 전',y,S,20,2.14)
     if t>=82:txt(str(before)+' →',y,S,23,2.1)
     if (t>=72+i*1.24 and t<82) or t>=82.6+i*1.05:txt(str(before if t<82 else after),y,colors[c],32,3.07)
    txt(state([(71,'다섯 표의 점수 합산'),(75,'A > B'),(76,'A와 B의 상대 순서는 그대로'),(82,'점수 다시 합산'),(85,'A > B    →    B > A'),(92,'무관한 대안으로부터의 독립 위반')]),-3.48,G,28)
 else:
  if t<106:
   txt('케네스 애로',4.68,S,28)
   for i,o in enumerate(profiles):compact(-1.98,3.05-i*1.05,o,.28)
   arr(-.74+2j,.31+2j,S)
   arc(.94+2j,.5,c=G);txt('F',2,G,36,.94)
   arr(1.54+2j,2.32+2j,S)
   txt('?',2,W,44,2.96)
   txt('개인 순위',-.27,B,27,-1.97);txt('집단 순위',-.27,G,27,2.01)
   rule(-1.04)
   txt('F(R₁, R₂, …, Rₙ) = R',-2.49,W,36)
  else:
   txt('개인 순위    →    집단 순위',4.89,W,27)
   txt('후보 3명 이상  ·  유권자 유한',4.02,S,23)
   items=['모든 선호 순위를 허용','모두 A > B 이면 집단도 A > B','A와 B의 비교는 각자의 A·B 순서로만','모든 쌍을 비교하고 추이성을 유지']
   for i,w in enumerate(items):
    start=[106,108.2,110.3,112.6][i]
    if t>=start:
     y=2.94-i*1.02
     mark(-3.29+y*1j,[B,G,M,V][i],.106)
     txt(w,y,W if t<127 or i==int((t-127)/2.3)%4 else S,24,.24)
   rule(-.94)
   if t>=116:
    txt(state([(116,'네 조건을 모두 만족하면'),(120,'항상 결정권을 갖는 한 사람'),(124,'네 조건과 비독재는 양립 불가'),(131,'어떤 조건을 완화할 것인가?')]),-1.96,G,29)
    if 120<=t<124:
     compact(-1.85,-3.41,'BCA',.28);arr(-.56-3.41j,.56-3.41j,S);compact(1.85,-3.41,'BCA',.28)
    elif t>=124:txt('비독재  ·  고정된 결정권자가 없음',-3.39,M,24)
    else:txt('?',-3.38,W,43)
 return im



