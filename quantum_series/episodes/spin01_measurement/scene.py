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
audio=out/'양자_기본_스핀.mp3'
def seconds(s):
 h,m,s,ms=map(int,re.split('[:,]',s));return 3600*h+60*m+s+ms/1000
rows=[]
for block in (here/'captions.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
 idx,times,s=block.splitlines()
 rows.append([int(idx),*map(seconds,times.split(' --> ')),s])
# Internal caption changes use pauses in the supplied recording.
cuts={
1:[(2.94,'하나는'),(4.8,'때,')],2:[(9.55,'위한')],3:[(14.65,'불리는'),(16.47,'있으며,')],5:[(26.42,'사용하면,'),(28.13,'측정하더라도'),(30.87,'일이라는')],6:[(34.71,'마이너스 1로')],7:[(38.06,'방향에서')],8:[(43.98,'입자들을'),(45.83,'측정하면,')],9:[(51.44,'동일하지만,')],10:[(57.7,'관계를')],11:[(62.21,'표현하고,'),(64.04,'각각')],12:[(68.3,'기저벡터란')],13:[(73.23,'상태는')],14:[(78.64,'정사영하고,'),(79.99,'제곱하면')],16:[(88.76,'바꾸면')],17:[(94.36,'물리량을')],18:[(99.39,'측정에는')],19:[(103.92,'이루는'),(105.36,'하면,'),(107.46,'세타와'),(109.4,'더하여')],20:[(114.4,'결과가'),(116.43,'상태는'),(117.94,'곱하더라도')],21:[(121.98,'위해'),(123.7,'단위벡터에')],22:[(128.48,'세타에서')],23:[(132.71,'동일하려면')],25:[(140.8,'회전시키면'),(143.88,'벡터가')],26:[(148.26,'상태벡터를'),(149.99,'정사영하고,')],27:[(154.8,'확률은')],28:[(159.99,'회전시키면'),(163.31,'회전하므로,')],29:[(169.76,'변화를'),(171.97,'표현하고,'),(174.71,'통해')]}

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

# Physical directions are clockwise from z. Real spinor coordinates
# are counterclockwise from |+z>; the two drawings never share axes.
def formula(y,s,h=W,size=59,a=1,x=520):
 txt(x,y,s,size,h,1,a)
def dial(x,y,r,deg,field=False):
 o=np.array([x,y]);n=direction(radians(90-deg));d=direction(-radians(deg))
 ring(o,r,D,4)
 for j in range(36):
  w=direction(j*pi/18)
  ln(o+w*r,o+w*(r-(18 if j%3==0 else 8)),M,3,.65)
 if field:
  for j in range(-4,5):
   for k in range(5):
    u=((T*.48+k/5)%1)
    q=o+d*r*j*.15+n*(u-.5)*1.36*r
    ln(q,q+n*18,Z,4,.68*sin(pi*u))
 ln(o,o+[0,-r],M,3,dash=True)
 ring(o,.46*r,G,4,1,-pi/2,radians(deg-90))
 for j,h in [(1,X),(-1,Y)]:
  q=o+j*n*r
  arrow(o,q-j*n*27,h,6)
  dot(q,30,B);ring(q,29,h,4);txt(*q,'+' if j==1 else '−',41,h,1)
 dot(o,38,B);ring(o,38,Z,3);txt(*o,'e⁻',40,W,1)
def bars(p,y,alpha=1):
 for j,(v,h) in enumerate([(p,X),(1-p,Y)]):
  x=310+420*j
  txt(x,y,'+1' if not j else '−1',54,h,1,alpha)
  ln((x-165,y+64),(x+165,y+64),D,16,alpha)
  if v>1e-5:ln((x-165,y+64),(x-165+330*v,y+64),h,16,alpha)
  txt(x,y+148,f'{100*v:.1f}%'.replace('.0%','%'),60,h,1,alpha)
def intro():
 deg=65*at(1,5)-65*at(7.4,11)+70*at(16.3,19.7)-70*at(22.6,26.3)+90*at(26.4,28.5)-90*at(30.5,33)
 if T<12.15:
  txt(520,242,'양자역학의 기본 원리',43,M)
  txt(520,352,'스핀과 측정 확률',75,W)
  for j in range(9):
   u=(T*.38+j/9)%1
   q=(150+740*u,1210)
   dot(q,23,Z,sin(pi*u));dot(q,9,W,sin(pi*u))
  txt(520,1355,'측정 결과를 예측할 수 있을까?' if T<7.3 else '전자 스핀',48,G)
 else:
  txt(520,233,'전자 고유의 각운동량' if T<22.45 else '스핀 성분의 두 측정값',47,W)
  formula(354,'s = ½' if T>=19.85 else 'e⁻',G,70)
  formula(1198,'θ = %.0f°'%deg,M,50,1-at(24.6,25.6))
  for j,h in enumerate([X,Y]):
   x=300+440*j
   sign=['+','−'][j]
   u=at(32.25,34.6)
   txt(x,1300,sign+'ℏ/2',76,h,1,at(24,26)*(1-u))
   txt(x,1300,sign+'1',76,h,1,u)
  formula(1430,'2 S / ℏ',M,49,at(33,35))
 dial(520,800,276,deg,True)
def experiment():
 deg=90*at(42.1,45.9)-90*at(49.8,51.6)+90*at(51.9,54.4)-90*at(56.9,59.45)
 p=cos(radians(deg/2))**2
 txt(520,228,'같은 상태로 준비한 전자',46,W)
 for j in range(11):
  q=np.array([165+j*71,357])
  ring(q,26,Z,3);arrow(q+[0,15],q-[0,16],G,4)
 dial(520,736,230,deg)
 formula(1077,f'θ = {deg:.0f}°',G,54)
 bars(p,1215,at(37,38))
 if T>=54.5:formula(1483,'P(+) = ?',W,53,at(54.5,55.4))
def state(o,r,beta,project=0,labels=True,square=0):
 # Fixed prepared state |+z> and two orthogonal analyzer eigenvectors.
 n=direction(beta);d=direction(beta+pi/2);psi=o+[r,0]
 ring(o,r,D,4)
 for w in [n,d]:
  ln(o-w*r,o+w*r,M,3,.55,dash=True)
 ring(o,.4*r,G,4,1,-beta,0)
 path([o+36*n,o+36*(d+n),o+36*d],M,3)
 for w,h,label in [(n,X,'+'),(d,Y,'−')]:
  arrow(o,o+w*r,h,9)
  if labels:txt(*(o+w*(r+48)),label,55,h,1)
  if project:
   q=o+w*r*w[0]
   if square:
    side=q-o
    other=np.array([side[1],-side[0]])*square*(1 if h==X else -1)
    corners=[o,q,q+other,o+other,o]
    path(corners,h,a=.24,fill=True);path(corners,h,3,.72)
   ln(psi,mix(psi,q,project),h,4,dash=True)
   if abs(w[0])>.001:ln(o,mix(o,q,project),h,13,.85)
   point(mix(psi,q,project),h,10)
 arrow(o,psi,G,5);point(psi,G,10);dot(o,7,W)
def basis():
 o=np.array([520.,742.]);r=289
 txt(520,220,'양자 상태 공간',49,W)
 txt(520,300,'수직 측정의 기저',39,M,a=at(62,63)*(1-at(82,82.45)))
 ring(o,r,D,4)
 a=at(62.3,64.25);b=at(64.25,66.7)
 for w,h,l,u in [(direction(0),X,'|+z⟩',a),(direction(pi/2),Y,'|−z⟩',b)]:
  arrow(o,o+w*r*u,h,12)
  txt(*(o+w*(r+62)),l,45,h,1,u)
 if b: path([o+[0,-42],o+[42,-42],o+[42,0]],M,4,b)
 angle=.97*(at(67.2,69.85)-at(70.15,71.9))
 q=o+r*direction(angle)*at(59.6,61.6)
 if angle:
  for w,h in [([q[0],o[1]],X),([o[0],q[1]],Y)]:ln(q,w,h,4,dash=True)
 arrow(o,q,G,6);point(q,G,11)
 txt(*(q+[-50,68]),'ψ' if not angle else 'v',61,G,1)
 if 75.8<=T<82.5:
  side=r*at(78.7,80.1)
  path([o,q,q+[0,side],o+[0,side],o],X,a=.16,fill=True)
  path([o,q,q+[0,side],o+[0,side],o],X,3,at(78.7,80.1))
  point(o,Y,11)
 if T<75.8:
  formula(1222,'ψ = |+z⟩' if T>=71.9 else 'v = a |+z⟩ + b |−z⟩' if angle else 'ψ',G,60)
 else:
  for j,h in enumerate([X,Y]):
   x=310+420*j
   txt(x,1185,'1²' if not j else '0²',63,h,1,at(75.8+j,77+j))
  bars(1,1275,at(78.7,80))
  txt(520,300,'보른 규칙',44,G,a=at(82.5,83.4))
def paired(deg,proj=0,final=False,unknown=False):
 deg=round(deg)
 txt(235,265,'측정 장치',40,M)
 txt(760,265,'양자 상태 공간',40,M)
 dial(235,595,158,deg)
 if unknown:
  ring((760,595),160,D,4)
  arrow((760,595),(920,595),G,6)
  txt(760,514,'?',66,M,1)
 else:state(np.array([760.,595.]),160,radians(deg/2),proj)
 formula(912,f'θ = {deg:.0f}°',W,51,x=235)
 formula(912,'α = ?' if unknown else f'α = {deg/2:.1f}°'.replace('.0°','°'),G,51,x=760)
 if final:
  formula(1104,'P(+) = cos²(θ / 2)' if T<161.8 or 166.25<=T<174.65 else 'cos² 45° = ½',W,61)
  bars(cos(radians(deg/2))**2,1250)
def question():
 paired(90*at(86,90.6),unknown=True)
 txt(520,1175,'측정 기저는 얼마나 돌까?',48,G)


def matrix(x,y,vals,h=W,dx=115,dy=94,size=50,a=1):
 for j in [-1,1]:
  p=x+j*(dx*.5+size*(2.02 if dx>150 else 1.06))
  path([(p-j*20,y-dy),(p,y-dy),(p,y+dy),(p-j*20,y+dy)],h,4,a)
 for k,v in enumerate(vals):
  txt(x+dx*(k%2-.5),y+dy*(k//2-.5),v,size,h if v!='0' else M,1,a)
def matrices():
 deg=90*at(92,96.5)-90*at(97,99.6)+80*at(101.75,105.35)
 if T<96.75:
  o=np.array([515,685]);r=270
  txt(520,222,'측정할 물리량',46,M)
  ring(o,r,D,4)
  for ang,h in [(18,G),(deg-18,X)]:
   arrow(o,o+r*direction(radians(ang)),h,7)
  formula(1200,'A(θ) v = w',W,68)
  formula(1330,f'θ = {deg:.0f}°',M,52)
  return
 txt(520,208,'스핀 측정 행렬  ·  xz 평면',45,W)
 for j,h in enumerate([Z,X]):
  x=293+j*456
  dial(x,455,121,90*j)
  txt(x,666,['수직','수평'][j],40,h)
  matrix(x,845,[['1','0','0','−1'],['0','1','1','0']][j],h)
  formula(1032,['× cos θ','× sin θ'][j],h,53,at(105.3+1.8*j,106.5+1.8*j),x)
 formula(846,'+',W,60,at(108.1,109))
 if T<101.75:
  formula(1100,'Z',Z,58,x=293);formula(1100,'X',X,58,x=749)
 else:
  formula(1170,f'θ = {deg:.0f}°',G,44,1-at(108.5,108.9))
  formula(1350,'A(θ) =',W,53,at(109.2,110),196)
  matrix(617,1350,['cos θ','sin θ','sin θ','−cos θ'],W,233,97,53,at(109.2,111.5))
  for k,val in enumerate(['cos θ','sin θ','sin θ','−cos θ']):
   j=int(k in (1,2));u=at(108.9+j*.25,110.95+j*.25)
   if 0<u<1:
    q=mix((293+456*j+115*(k%2-.5),845+94*(k//2-.5)),(617+233*(k%2-.5),1350+97*(k//2-.5)),u)
    dot(q,14,[Z,X][j],sin(pi*u)*ease((abs(q[1]-1032)-36)/40))
def eigen():
 theta=80
 alpha=40*at(112.4,115.8)-25*at(120.1,123.6)+25*at(131.1,135.6)
 beta=theta-alpha
 o=np.array([478.,900.]);r=319
 formula(235,'A(θ) =',W,48,x=191)
 matrix(614,235,['cos θ','sin θ','sin θ','−cos θ'],M,222,80,46)
 ring(o,r,D,4)
 ln(o-[r,0],o+[r+46,0],M,3)
 ln(o+[0,r],o-[0,r+35],M,3)
 if T>126.5:
  q=o+r*direction(radians(40))
  ln(o,mix(o,q,at(126.55,129.2)),M,4,dash=True)
 u=at(116.35,118.65)-at(120,120.8)+at(123.7,125.95)
 v=direction(radians(alpha));w=direction(radians(beta))
 ring(o,118,G,5,1,-radians(alpha),0)
 ring(o,158,X,4,u,-radians(beta),0)
 arrow(o,o+r*w*u,X,12)
 arrow(o,o+r*v,G,6)
 point(o+r*v,G,11)
 if u>.99:ring(o+r*w,22,X,4)
 dot(o,8,W)
 formula(433,f'α = {alpha:.0f}°',G,53,x=269)
 formula(433,f'θ − α = {beta:.0f}°',X,51,u,748)
 formula(1104,'θ = 80°',M,44,x=644)
 if T>120:
  txt(209,1150,'입력',35,G);txt(209,1218,'출력',35,X,a=u)
  ln((107,1150),(145,1150),G,6);ln((107,1218),(145,1218),X,6,u)
 if T<120:
  formula(1360,'A(θ) v = v',W,65,at(114,116))
 elif T<125.75:
  formula(1360,'v(α) = (cos α, sin α)ᵀ',G,57)
 elif T<131.1:
  if T<128.45:
   formula(1320,'cos θ cos α + sin θ sin α',W,49)
   formula(1414,'sin θ cos α − cos θ sin α',X,49)
  else:formula(1310,'A(θ) v(α) = v(θ − α)',W,58)
  formula(1430,'= (cos(θ − α), sin(θ − α))ᵀ',X,48,at(128.45,129.3))
 elif T<135.65:formula(1352,'α = θ − α',W,69)
 else:formula(1352,'2α = θ' if T<136.82 else 'α = θ / 2',G,73)
def result():
 deg=80-80*at(138.25,139.8)+60*at(139.8,145.7)+30*at(157.65,160)-90*at(166.25,169.8)+90*at(170,174.6)
 if T<146.2:
  paired(deg)
  formula(1222,'α = θ / 2',G,75)
 elif T<157.65:
  txt(520,222,'양자 상태 공간',46,M)
  o=np.array([504.,727.]);r=263
  state(o,r,radians(deg/2),at(146.2,149.8),square=at(149.9,151.6))
  formula(309,'α = θ / 2 = 30°',G,54)
  for j,h in enumerate([X,Y]):
   x=310+420*j
   label=['cos α','sin α'][j] if T<150 else ['cos² α','sin² α'][j]
   formula(1175,label,h,55,at(147.2,149.5),x)
  if T<152.4:bars(.75,1270,at(150,151.65))
  else:
   formula(1324,'P(+) = cos²(θ / 2)',X,65,at(152.4,153.35))
   formula(1440,'= 0.75',W,50,at(154.2,156))
 else:paired(deg,1,True)
def frame(t):
 global T
 clock.set_value(t);T=clock.get_value()
 ink(B);c.paint()
 parts=[(0,intro,'스핀과 측정 확률'),(36.6,experiment,'측정 방향과 확률'),(59.6,basis,'상태와 기저'),(85.7,question,'두 공간의 회전'),(91.75,matrices,'측정과 행렬'),(112.4,eigen,'고유벡터 찾기'),(138.25,result,'회전과 확률')]
 for j,(start,fn,label) in enumerate(parts):
  stop=parts[j+1][0] if j+1<len(parts) else 180
  if start<=t<stop:txt(74,86,label,34,X,left=True)
  group(fn,(at(start-.24,start+.24) if j else 1)-at(stop-.24,stop+.24))
 ln((427,86),(954,86),D,3);ln((427,86),(427+527*t/177,86),X,4)
 for a,b,s in caps:
  if a<=t<b:
   lines=wrap(s)
   for k,l in enumerate(lines):txt(500,1650+(k-(len(lines)-1)/2)*72,l,48,W)
   break
 c.get_target().flush()
if __name__=='__main__':
 if '--check' in sys.argv:
  ts=[3,22,38,48,61,80,85,89,110,115,123,129.8,136,143,151.9,155,164,176]
  im=Image.new('RGB',(6*225,3*400))
  for j,t in enumerate(ts):
   frame(t);im.paste(Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').resize((225,400)),(j%6*225,j//6*400))
  im.save(root/'media/spin01_check.jpg',quality=96)
 else:
  preview='--preview' in sys.argv
  dest=out/('spin01_preview.mp4' if preview else 'spin01.mp4')
  args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-i',str(audio)]
  if preview:args+=['-vf','scale=360:640']
  args+=['-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','16','-b:v','0','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)]
  pr=subprocess.Popen(args,stdin=-1)
  for n in range(round(rows[-1][2]*30)):
   frame((n+.5)/30);pr.stdin.write(buf.data)
  pr.stdin.close();assert pr.wait()==0



