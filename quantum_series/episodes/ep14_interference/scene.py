from pathlib import Path
import sys,math,bisect,json,hashlib
from functools import lru_cache
from PIL import Image,ImageDraw
from manim import Text,config
from manim.camera.camera import Camera
D=Path(__file__).resolve().parent
root=D.parents[2];sys.path.insert(0,str(root))
from quantum_series.shared.theme import BG,INK as W,GOLD as G,FONT
B='#54DBEA';M='#C1A1FF';S='#A3B7D4';L='#354B68';J='#122239';R='#FF9783'
cache=root/'media/quantum14';cache.mkdir(parents=True,exist_ok=True)
config.frame_width=9;config.frame_height=16
cam=Camera(pixel_width=1080,pixel_height=1920,background_opacity=0)
caps=json.loads((D/'timing.json').read_text('utf8'))['captions']
starts=[p for p,q,c in caps]
@lru_cache(512)
def sprite(s,c,z,m,res):
 path=cache/(hashlib.sha256(str((s,c,z,m,3)).encode()).hexdigest()+'.png')
 if not path.exists():
  o=Text(s,font=FONT if any('가'<=i<='힣' for i in s) else 'Cambria Math',font_size=z,color=c,disable_ligatures=True)
  if o.width>m:o.scale_to_fit_width(m)
  cam.reset();cam.capture_mobjects([o])
  a=cam.get_image().convert('RGBA');a.crop(a.getchannel('A').getbbox()).save(path)
 a=Image.open(path).convert('RGBA')
 if res!=1080:a=a.resize(tuple(max(1,round(v*res/1080)) for v in a.size),Image.Resampling.LANCZOS)
 return a
def mix(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b))
def frame(f,res=1080):
 t=f/30;u=res/9
 im=Image.new('RGB',(res,round(16*u)),BG);d=ImageDraw.Draw(im)
 def xy(p):return round((4.32+p[0])*u),round((8-p[1])*u)
 def k(a,b):
  h=min(1,max(0,(t-a)/(b-a)));return h*h*(3-2*h)
 def line(a,b,c=L,w=.03):d.line([xy(a),xy(b)],c,max(1,round(w*u)))
 def dot(p,r,c):
  x,y=xy(p);v=r*u;d.ellipse((x-v,y-v,x+v,y+v),c)
 def box(x,y,w,h,c=J,edge=None):
  d.rounded_rectangle([xy((x-w/2,y+h/2)),xy((x+w/2,y-h/2))],radius=.13*u,fill=c,outline=edge,width=max(1,round(.018*u)))
 def txt(s,y,x=0,c=W,z=32,m=7.35,cap=False):
  a=sprite(s,c,z,m,res);i,j=xy((x,y));i-=a.width//2;j-=a.height//2
  assert i>=0 and i+a.width<=res and j>=0 and j+a.height<=(14.8 if cap else 12.85)*u,(t,s,i,j)
  im.paste(a,(i,j),a)
 def arrow(a,b,c,w=.08):
  x,y=b;dx=x-a[0];dy=y-a[1];r=math.hypot(dx,dy)
  if r<.055:return
  v=min(.25,r*.65);dx*=v/r;dy*=v/r
  line(a,(x-dx*.75,y-dy*.75),c,w)
  d.polygon([xy(b),xy((x-dx+dy*.48,y-dy-dx*.48)),xy((x-dx-dy*.48,y-dy+dx*.48))],c)
 def result(label,eq,c=G):
  box(0,-2.97,7.26,2.05,J,L);txt(label,-2.48,c=S,z=25);txt(eq,-3.36,c=c,z=43,m=6.9)
 def pair(y,plus=False):
  for j,(lab,col) in enumerate([('위쪽 경로',B),('아래쪽 경로',M)]):
   x=3.72*(j-.5);box(x,y,3.43,1.82,J,L);txt(lab,y+.42,x,col,24)
   txt('25%' if not plus else ('+0.5' if not j else '−0.5'),y-.34,x,col,42)
 titles=[(0,'길을 더 열면 확률은?'),(4.2,'두 길을 열었더니 0%'),(7,'광자 한 개씩 보내기'),(12,'두 갈래로 나뉘는 경로'),(18,'두 개의 검출기'),(22,'아래쪽을 막으면'),(36,'위쪽을 막으면'),(41,'두 경로를 모두 열면?'),(50,'첫 번째 검출기는 조용하다'),(53,'같은 25%에 숨은 차이'),(57,'복소평면'),(65,'같은 길이, 반대 방향'),(69,'길이를 제곱하면'),(80,'순서를 바꾸면?'),(83,'두 화살표의 합'),(93,'연산 순서가 만든 차이'),(98,'다시, 첫 번째 검출기'),(102,'크기와 위상'),(107,'확률 진폭'),(111,'서로 반대인 두 진폭'),(116,'한 경로씩 열면'),(122,'두 경로를 함께 열면'),(131,'상쇄 간섭'),(133,'두 번째 검출기에서는?'),(141,'같은 방향의 두 진폭'),(151,'보강 간섭'),(153,'위상이 바꾼 도착 확률'),(161,'양자컴퓨터의 간섭')]
 title=[s for a,s in titles if t>=a][-1]
 tag='단일 광자 실험' if t<57 else '복소수와 덧셈' if t<98 else '확률 진폭과 간섭' if t<161 else '양자 계산'
 txt(tag,6.91,c=B,z=23);txt(title,5.94,z=39)
 line((-3.65,5.22),(3.65,5.22))
 def apparatus():
  scale=1-.68*k(57,59)+.68*k(98,100)-.23*(k(135,137)-k(141,143))
  Y=2.16+1.95*(1-scale)
  def p(x,y):return (x*scale,Y+y*scale)
  src=p(-3.32,-1.44);a=p(-1.88,0);b=p(1.88,0)
  out=[p(3.14,1.26),p(3.14,-1.26)]
  ready=t<7 or t>=12
  if ready:
   line(src,a,S,.045)
   for j,col in enumerate([B,M]):
    sign=1-2*j;v=p(0,sign*1.88);stop=mix(a,v,.56)
    off=(k(22,23)-k(36,37)+k(116,116.6)-k(119,119.6) if j else k(36,37)-k(41,42)+k(119,119.6)-k(122,123))
    if t<7 and j:off=1-k(1.6,2.8)
    closed=off>.5
    h=k(12,15) if 12<=t<18 else 1
    line(a,mix(a,v,h),col,.065)
    if h>.98:
     line(v,mix(v,b,k(15,17) if 12<=t<18 else 1),L if closed else col,.06)
     line(p(-.39,sign*1.88),p(.39,sign*1.88),W,.105)
    if closed:line(stop,v,L,.07)
    if off:
     x,y=stop;x-=.65*(1-off);y+=sign*.65*(1-off)
     line((x-.23,y+sign*.23),(x+.23,y-sign*.23),R,.13)
    if h>.99 and not 57<t<100 and not 12<=t<18:
     h1=(t*.76)%1
     q=mix(a,v,2*h1) if h1<.5 else mix(v,b,h1*2-1)
     if not closed or h1<.28:dot(q,.094,col);dot(q,.045,W)
    if t<7 or t>=18:
     selected=(j==0 if t<133 else j==1)
     dark=(t<7 and t>2.4 or 50<=t<57 or 100<=t<116.5 or 122.5<=t<161) and j==0
     c=L if dark else G if j and (t<7 or t>=50) and not 116.5<=t<122.5 else S
     line(b,out[j],c,.05)
     single=t<2.4 or 22<=t<41 or 116.5<=t<122.5
     if single:dark=False
     if ((single and int(t*1.52)%4==2*j) or (not single and j==1 and (t<7 or t>=50))) and not 57<t<100:
      dot(mix(b,out[j],(t*1.52)%1),.07,G)
     dot(out[j],(.34 if selected else .29)*scale,G if selected else S);dot(out[j],.255*scale,J)
     if scale>.73:txt('D'+str(j+1),out[j][1],out[j][0],W,21,.47)
   for h0 in ([a,b] if t<7 or t>=15 else [a]):
    x,y=h0;line((x-.36*scale,y),(x+.36*scale,y),G,.1*scale)
    dot(h0,.063*scale,W)
   if 12<=t<22:
    txt('분할기 1',Y+.52,-2.64,G,22)
    if t>=15:txt('분할기 2',Y-.82,2.5,G,22)
  if 7<=t<12:
   line(src,a,L);txt('단일 광자원',-.18,-2.64,B,24)
  dot(src,.23*scale,L);dot(src,.14*scale,G)
  if scale>.73:dot(mix(src,a,(t*1.52)%1),.082,G)
  if 22<=t<41:
   txt('흡수',Y+(-1 if t<36 else 1),-2,R,23)
 if t<59 or 98<=t<161:apparatus()
 if t<57:
  if t<7:result('첫 번째 검출기   D1','25%' if t<2 else '25%   →   ?' if t<4.2 else '25%   →   0%')
  elif t<22:
   if t<12:
    for i in range(6):dot((-2.7+i*1.08,-2.28),.095,G if i<=int((t-7)*1.4) else L)
    txt('광자',-3.27,c=S,z=26)
   else:
    txt('마흐–젠더 간섭계',-1.49,c=W,z=32)
    txt('빔 분할기',-2.69,-1.95,G,25);txt('거울',-2.69,1.95,W,25)
    for x,c in [(-1.95,G),(1.95,W)]:line((x-.52,-3.34),(x+.52,-3.34),c,.11)
  elif t<41:
   txt('처음 보낸 광자 전체',-.82,c=S,z=25)
   for i,(name,c,n) in enumerate([('흡수',R,50),('D1',G,25),('D2',B,25)]):
    y=-1.69-i*1.04;txt(name,y,-3,c,26);line((-2.21,y),(1.96,y),L,.21)
    h=k(23+i,25.5+i) if t<36 else 1
    line((-2.21,y),(-2.21+4.17*n/100*h,y),c,.21)
    if h>.99:txt(str(n)+'%',y,2.87,c,34)
  elif t<53:
   txt('D1',-.89,c=S,z=30)
   if t<50:result('예상','25%  +  25%  =  50% ?')
   else:result('실제 도착 확률','0%')
  else:pair(-2.3)
 if 57<=t<100:
  y=1.85-2.98*k(98,100)
  h=k(57,60)*(1-k(98,99.8))
  for j in range(-4,5):
   if abs(j)<4:line((j*.84,y-2.52*h),(j*.84,y+2.52*h),J,.019)
   if abs(j)<3:line((-3.36*h,y+j*.84),(3.36*h,y+j*.84),J,.019)
  line((-3.51*h,y),(3.51*h,y),S);line((0,y-2.56*h),(0,y+2.56*h),S)
  if h>.96 and t<98:
   txt('Im',4.57,.42,S,23);txt('Re',y-.39,3.34,S,23);txt('0',y-.39,.23,S,23)
  dot((0,y),.077,W)
  q=k(83,86);v=2.52*k(61,63)
  if t>=61:
   arrow((0,y),(v,y),B)
   x=q*2.52;dy=.29*q
   arrow((x,y+dy),(x-2.52*k(63,65),y+dy),M)
   if 65<=t<98:
    txt('+0.5',y-.55,1.76,B,30);txt('−0.5',y+.78,-1.76+3.52*q,M,30)
  if 87<=t<98:
   r=k(87,89.7);l=k(89.7,92.5)
   dot((2.52*(r-l),y+.29*math.sin(math.pi*l)),.142,G)
   if t>=92.5:txt('합 = 0',y+1.48,c=G,z=31)
  if t<61:pair(-2.54)
  elif t<69:pair(-2.54,True)
  elif t<80:
   for i,c in enumerate([B,M]):
    txt(('|+0.5|²' if not i else '|−0.5|²')+('  =  0.25' if t>=71.3+i else ''),-1.42-i*1.02,c=c,z=37)
   if t>=75:txt('방향은 사라지고 길이만 남는다',-3.78,c=G,z=26)
  elif t<93:result('먼저 더하기','0.5 + (−0.5)'+(' = 0' if t>92 else ''))
  elif t<98:
   txt('|0.5|² + |−0.5|² = 0.5',-1.77,c=S,z=33)
   if t>=95:txt('|0.5 − 0.5|² = 0',-3.16,c=G,z=40)
 if 100<=t<153:
  y=-1.12
  line((-3.48,y),(3.48,y),L)
  if t<111:
   ang=math.pi*.26*math.sin(math.pi*k(102,107))
   if 102<=t<107:
    line((0,y-.58),(0,y+1.05),S)
    arrow((0,y),(2.52*math.cos(ang),y+2.52*math.sin(ang)),B)
    result('복소수','길이  →  크기      방향  →  위상')
   else:
    arrow((0,y),(2.52,y),B);arrow((0,y),(-2.52,y),M)
    result('확률 진폭  →  확률','P = |a|²' if t>=107 else '0.5    ≠    0')
  else:
   shift=k(124,127)-k(133,135);phase=1-k(137,141)
   both=k(141,144);join=k(145,148)
   x=-1.36*both-1.12*join;v=2.52-.73*(k(135,137)-k(141,143))
   ax=x+v*(shift+join);ay=y+.29*shift+.53*(both-join)
   if not 119.5<=t<122.5:arrow((x,y),(x+v,y),B)
   if not 116.5<=t<119.5:arrow((ax,ay),(ax+v*math.cos(math.pi*phase),ay+v*math.sin(math.pi*phase)),M)
   dot((x,y),.075,W)
   if t<116:result('D1   ·   반대 방향','+0.5       −0.5')
   elif t<122:result('D1   ·   한 경로만 열었을 때','|+0.5|² = 25%' if t<119.5 else '|−0.5|² = 25%')
   elif t<133:result('D1   ·   두 경로의 합','|0.5 − 0.5|²'+(' = 0%' if t>=128 else ''))
   elif t<141:result('D2   ·   출력이 바뀌면','두 진폭의 상대 위상')
   else:result('D2   ·   같은 방향','|0.5 + 0.5|²'+(' = 100%' if t>148 else ''))
 if t>=153:
  h=k(161,163)
  if t>=161:
   txt('계산 경로',4.47,-2.3,S,25);txt('측정 결과',4.47,2.36,S,25)
   for i,c in enumerate([B,M]):
    a=(-2.49,3.28-2.52*i)
    for j in range(2):line(a,(2.48,3.28-2.52*j),c,.045)
    dot(a,.16,c)
   for j,lab in enumerate(['원하지 않는 결과','원하는 결과']):
    y=3.28-2.52*j;box(2.19,y,2.93,1.18,J,L);txt(lab,y,2.19,G if j else S,24,2.65)
  for i in range(2):
   y=-1.29-1.95*i
   txt(('D1','D2')[i] if not h else ('상쇄','보강')[i],y,-3,W,26)
   factor=1 if t<161 else .25+.75*(k(162,165) if i else k(165.5,168.5))
   arrow((-2.19,y),(-2.19+1.74*factor,y),B)
   arrow((-2.19+1.74*factor,y+.26*(1-i)),(-2.19+3.48*factor if i else -2.19,y+.26*(1-i)),M)
   txt(('0%','100%')[i] if not h else ('감소','증가')[i],y,2.55,G if i else S,32)
 line((-3.59,-4.84),(3.59,-4.84),L,.018)
 lines=caps[bisect.bisect_right(starts,f)-1][2].split('\n')
 for j,s in enumerate(lines):txt(s,-5.93+((len(lines)-1)/2-j)*.69,-.12,W,31,7.08,True)
 return im


