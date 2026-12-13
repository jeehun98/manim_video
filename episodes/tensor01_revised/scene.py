"""Persistent world coordinates and orthographic camera. Manim draws the vector assets."""
import sys,os,json,subprocess,bisect,textwrap,math
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
from manim import *
D=Path(__file__).resolve().parent
root=D.parents[1];sys.path.insert(0,str(root))
from episodes.tensor01_triangle.scene import cell,t,pt,B,M,G,V,W,S,NAVY
from manim.camera.camera import Camera
config.frame_width=9;config.frame_height=16
caps=json.loads((D/'timing.json').read_text('utf8'))['captions']
bg='#09121E'
abc=[B,M,V];edgecolors=[M,V,B]
# a,b,c,d and e,f,g,h in row-major order. Output signs in row-major order.
rows=[('a+d','e+h','+00+'),('c+d','e','00+−'),('a','f−h','0+0+'),('d','g−e','+0+0'),('a+b','h','−+00'),('c−a','e+f','000+'),('b−d','g+h','+000')]
def verify_products():
 for x in np.eye(4,dtype=int):
  for y in np.eye(4,dtype=int):
   vals=dict(zip('abcdefgh',list(x)+list(y)))
   def linear(s):return sum((-1 if i and s[i-1]=='−' else 1)*vals[c] for i,c in enumerate(s) if c in vals)
   result=sum(linear(a)*linear(b)*np.array([{'0':0,'+':1,'−':-1}[c] for c in w]) for a,b,w in rows)
   assert np.array_equal(result.reshape(2,2),x.reshape(2,2)@y.reshape(2,2))
verify_products()
# A key identifies a mathematical object across shots.
keys=[];objects={};links={};view=(0,1,1)
def key(sec,dur=1):
 global objects,links
 keys.append((sec,dur,objects.copy(),links.copy(),view))
def put(k,s,x,y,c=W,z=36,w=7,box=0,h=.94):
 objects[k]=(x,y,(s,c,z,w,box,h))
def wire(k,a,b,c=S,dash=False):links[k]=(a,b,c,dash)
def keep(*prefix):
 for k in list(objects):
  if not k.startswith(prefix):del objects[k]
 for k,(a,b,*_) in list(links.items()):
  if a not in objects or b not in objects:del links[k]
def title(s):put('title',s,0,6.16,W,34)
def note(s,c=G,y=-3.22):put('note',s,0,y,c,42)
def mat(j,x,y,hot=(),letters=False):
 for l in range(4):
  s='abcdefghijkl'[4*j+l] if letters else 'abc'[j]+['₁₁','₁₂','₂₁','₂₂'][l]
  if j==2 and letters:s='C'+['₁₁','₁₂','₂₁','₂₂'][l]
  put(str(j)+str(l),s,x+(l%2-.5)*1.24,y+(.5-l//2)*1.12,G if l in hot else abc[j],32,1.15,1,1.02)
def mats(h=((),(),()),letters=False):
 for j,(x,y) in enumerate([(-1.96,3.87),(1.96,3.87),(0,-.75)]):mat(j,x,y,h[j],letters)
 put('times','×',0,3.87,G,43)
def triangle(p='T',x=0,y=2.2,r=2.4,common=False,n=3,labels=True,dx=0):
 for j,(u,v) in enumerate([(dx,.866*r),(-r,-.866*r),(r,-.866*r)]):
  s='ℓ' if common else ['(i, j)','(j, k)','(i, k)'][j]
  put(p+str(j),s,x+u,y+v,G if common else abc[j],32,1 if common else 1.48,1,.85)
 for j in range(n):
  wire(p+str(j),p+str(j),p+str((j+1)%3),G if common else edgecolors[j],common)
  if labels and not common:put(p+'e'+str(j),'jki'[j],x+[-r/2-.48,0,r/2+.48][j],y+[.12,-.866*r-.49,.12][j],edgecolors[j],34)
title('2 × 2 행렬의 곱');mats();key(0,0)
for j in range(4):
 mats(([j//2*2,j//2*2+1],[j%2,j%2+2],[j]))
 put('eq',['a₁₁b₁₁ + a₁₂b₂₁','a₁₁b₁₂ + a₁₂b₂₂','a₂₁b₁₁ + a₂₂b₂₁','a₂₁b₁₂ + a₂₂b₂₂'][j],0,1.57,G,38)
 for k in [2*j,2*j+1]:put('m'+str(k),'×',(k-3.5)*.86,-3.25,B,30,.7,1,.7)
 key(.55+j*.98,.52)
title('스트라센의 곱셈');mats(((0,3),(0,3),(0,3)))
put('eq','(a₁₁ + a₂₂)(b₁₁ + b₂₂)',0,1.55,G)
keep('0','1','2','times','title','eq','m')
for j in range(7):put('m'+str(j),str(j+1),(j-3)*.98,-3.15,M,31,.83,1,.8)
del objects['m7'];key(5,1.2)
put('count','8 → 7',0,-2.33,G,32);key(7.4)
keep('0','1','2','title','times')
title('행렬이 커지면?');mats()
for j in range(3):put('T'+str(j),'n × n',[-1.96,1.96,0][j],[2.12,2.12,-2.43][j],abc[j],31)
note('r ≥ ?',y=-3.43);key(10,1)
view=(0,1.1,1.04);key(13,1.9)
view=(0,1,1);keep('title','T','note');title('행렬 곱셈의 기하학');triangle(n=0);key(16,1.65)
triangle();note('세 변에서 무엇을 공유할까?',W);key(19,1.55)
keep('T0','T1','T2','title');links.clear();mats();title('한 곱이 더해지는 위치')
for j in range(3):put('T'+str(j),['(i, j)','(j, k)','(i, k)'][j],[-1.96,1.96,0][j],[2.1,2.1,-2.55][j],abc[j])
key(22,1.45)
put('eq','Aᵢⱼ × Bⱼₖ → Cᵢₖ',0,1.16,W,35);key(24)
for j,sec in enumerate([26,29.55,33]):
 mats(tuple([1 if l==0 else 3 if l==1 else 1] if l<=j else [] for l in range(3)))
 note(['i = 1,   j = 2','j = 2,   k = 2','C₁₂  ←  C₁₂ + a₁₂ b₂₂'][j],y=-3.43)
 view=([-.14,.14,0][j],1.18 if j!=2 else .86,1.045)
 key(sec,1.25)
view=(0,1,1);keep('T','title');title('세 쌍의 인덱스');triangle(n=0);key(37,1.85)
for j in range(3):
 triangle(n=j+1);note(['A 와 B 의 공통 인덱스  j','B 와 C 의 공통 인덱스  k','C 와 A 의 공통 인덱스  i'][j],edgecolors[j])
 key(40+2*j,1)
keep('title','T0','T1','T2');links.clear();title('한 번의 곱셈을 따라가기');mats(letters=True)
for j in range(3):put('T'+str(j),'ABC'[j],[-1.96,1.96,0][j],[2.05,2.05,-2.53][j],abc[j])
key(46,1.6)
view=(0,1.54,1.095);key(49,1.5)
for j,sec in enumerate([51,53.2,55.3,57,60]):
 mats(((0,3),(0,3) if j>=1 else (),(0,3) if j>=4 else ()),True)
 if j<2:
  for k in range(j+1):put('T'+str(k),['a + d','e + h'][k],[-1.96,1.96][k],2.02,abc[k])
 else:
  keep('title','0','1','2','times','T2')
  put('product','M₁ = (a + d)(e + h)',0,1.67,G,38)
 if j>=3:
  view=(0,1,1);objects.pop('T2',None)
  for k in range(j-2):
   put('out'+str(k),['C₁₁ = M₁ + ⋯','C₂₂ = M₁ + ⋯'][k],(-1+2*k)*1.88,-3,G,30,3.34,1)
   wire('out'+str(k),'2'+str(3*k),'out'+str(k),G)
 key(sec,1.1)
keep('title','0','1','2','product','times');title('곱셈 한 번을 기록하는 방법')
for j,sec in enumerate([63,65,68,71]):
 if j:
  k=j-1
  put('R0'+str(k),['a+d','e+h','+00+'][k],(k-1)*2.29,-3,abc[k],30,2.05,1)
 key(sec,1.1)
def table(n,sel):
 keep('title','R');title('스트라센의 일곱 가지 계산')
 for j in range(3):put('col'+str(j),['입력 A','입력 B','출력 계수'][j],(j-1)*2.14+.28,4.95,abc[j],26)
 for l in range(n):
  y=4-l*1.02
  put('num'+str(l),str(l+1),-3.36,y,G if sel==l else S,29)
  for j in range(3):put('R'+str(l)+str(j),rows[l][j],(j-1)*2.14+.28,y,G if sel==l else abc[j],28,1.94,1,.84)
 put('help','출력 순서   C₁₁   C₁₂   C₂₁   C₂₂',0,-3.35,S,25)
table(1,0);put('ex','+00+   →   C₁₁, C₂₂',0,1,G);key(74,1.65)
for i in range(2,8):table(i,0);key(77.55+(i-2)*.62,.52)
for i,sec in [(1,82),(3,83.8),(6,85.7)]:
 table(7,i);view=(.08,1.18-.05*i,1.035);key(sec,.85)
view=(0,1,1);keep('title','R6');key(87.52,.47);title('공유하는 계산 번호')
for j in range(3):put('R6'+str(j),rows[6][j],[-2.38,0,2.38][j],[.15,4.25,.15][j],abc[j],30,1.88,1)
put('center','ℓ = 7',0,1.74,G,38,1.7,1)
for j in range(3):wire('spoke'+str(j),'center','R6'+str(j),abc[j])
key(88,1.55)
for j in range(3):put('R6'+str(j),'ℓ',[-2.4,0,2.4][j],[.12,4.28,.12][j],G,32,1,1,.85)
put('center','ℓ = 1, …, r',0,1.72,G,33)
links.clear()
for j in range(3):wire('u'+str(j),'R6'+str(j),'R6'+str((j+1)%3),G,True)
key(90.4,1.35)
for j in range(3):objects['U'+str(j)]=objects.pop('R6'+str([1,0,2][j]))
links.clear()
triangle('U',common=True)
key(92.5,0)
def pair():
 triangle('U',-1.98,2.74,1.10,True)
 triangle('T',1.75,2.74,1.10,False,3,False)
keep('title','U');title('행렬 곱셈의 두 가지 표현')
triangle('U',-1.98,2.74,1.10,True);put('uc','공통 번호',-1.98,.6,G,28);key(93,1.45)
pair();put('tc','세 인덱스',1.83,.6,B,28);key(95,1.4)
put('us','ℓ',-1.98,-.65,G,44);put('ts','i, j, k',1.83,-.65,B,44);key(97)
title('텐서에 부여하는 비용');note('Δ₃(r)      →      Tₙ');key(99)
note('공유 비용은 얼마일까?',W);key(101.5)
keep('title','T0','T1','T2');links.clear();title('두 지점에서 1비트 공유')
for j,x in enumerate([-2.46,2.46]):put('T'+str(j),'1',x,2,B,36,1,1)
objects.pop('T2');wire('pair','T0','T1',B)
put('d','d',0,2.58,G,42);note('비용  =  거리 d',y=-.65);key(104,1.35)
objects['T2']=objects['T1'];links.clear();triangle('T',common=True)
for j in range(3):
 x,y,_=objects['T'+str(j)];put('T'+str(j),'1',x,y,G,34,1,1)
title('세 지점에서 같은 1비트 공유');put('d','P / 2',0,1.75,G,44)
note('비용  =  반둘레',y=-1.55);put('cond','대각 텐서 가격의 공동 볼록성 가정',0,-3.19,S,24)
key(108,1.55)
keep('title','T0','T1','T2','cond');links.clear();title('한 변의 길이가 1인 정삼각형');pair()
put('uc','공통 1비트',-1.98,.6,G,28);put('tc','각 변에 1비트',1.83,.6,B,28);key(112,1.35)
put('ts','1 + 1 + 1',1.83,-.65,B,34);key(114)
put('ts','3',1.83,-.65,B,46);key(115.35)
put('us','3 / 2',-1.98,-.65,G,40);key(117)
put('us','1.5',-1.98,-.65,G,46);key(118.4)
objects.pop('cond');title('인덱스의 정보량')
for i,n in enumerate([2,4,8,'n']):
 put('tc',f'각 변에 {n}가지',1.83,.6,B,28)
 put('bits',f'log₂ {n}'+(f' = {i+1}' if i<3 else ''),1.83,-1.91,B,35)
 key(120+i*1.48,.72)
objects.pop('bits');put('ts','3 log₂ n',1.83,-.65,B,39);put('uc','번호 r개',-1.98,.6,G,28);key(126)
put('bits','log₂ r',-1.98,-1.91,G,36);key(128)
objects.pop('bits');put('us','1.5 log₂ r',-1.98,-.65,G,39);key(130.45)
title('국소 선형변환');put('maps','eℓ ↦ uℓ        eℓ ↦ vℓ        eℓ ↦ wℓ',0,-2.7,W,32);key(133)
put('flow','→',0,3.4,W,44);put('maps','∑ℓ uℓ ⊗ vℓ ⊗ wℓ  =  Tₙ',0,-2.7,W,38);key(136)
put('op','≥',-.12,-.65,W,44);put('maps','비용은 증가하지 않는다',0,-2.7,W,31);key(139.8)
title('두 비용을 비교하면');objects.pop('maps')
put('ts','3 log₂ n',-1.99,-1.54,B,42);put('op','≤',0,-1.54,W,42);put('us','1.5 log₂ r',1.88,-1.54,G,42);key(143,1.3)
put('step','양변을 1.5로 나누기',0,-3.13,S,29);key(146.25)
put('ts','2 log₂ n',-1.99,-1.54,B,42);put('us','log₂ r',1.88,-1.54,G,42);put('step','log₂ n²  ≤  log₂ r',0,-3.13,W,40);key(148,.76)
put('ts','n²',-.96,-1.54,B,52);put('us','r',.96,-1.54,G,52);put('step','r ≥ n²',0,-3.22,G,55);key(149.95,1)
keep('title','U','T','step','uc','tc');title('쌍선형 곱셈 횟수의 하한')
put('ex','n = 2      4 ≤ 7 < 8',0,-1.11,W,40);key(152)
put('ex','하한 4     스트라센 7     기본 8',0,-1.11,W,28);key(155)
keep('title','T0','T1','T2','step');links.clear();title('비용의 비율과 지수')
def geometry(dx,height):
 for j,(x,y) in enumerate([(dx,height),(-2.5,1),(2.5,1)]):
  put('T'+str(j),'ABC'[j],x,y,abc[j],27,.8,1,.76)
  wire('side'+str(j),'T'+str(j),'T'+str((j+1)%3),edgecolors[j])
geometry(0,5)
put('ex','거리의 합 P    공통 비트 비용 D',0,-.12,W,27)
put('ratio','P log₂ n ≤ D log₂ r',0,-1.35,B,38);put('step','r ≥ nᵅ     α = P / D',0,-3.12,G,42);key(158,1.2)
geometry(-2,4);put('ratio','D = P / 2',0,-1.35,B,39);key(160.25,1.7)
geometry(1.9,4.75);put('step','α = P / (P / 2) = 2',0,-3.12,G,42);key(162.55,2)
geometry(0,5.33);title('삼각형으로 얻은 기존 하한');put('step','r ≥ n²',0,-3.12,G,62);key(165,1.6)
title('쌍선형 행렬 곱셈');put('ratio','3 log₂ n ≤ 1.5 log₂ r',0,-1.35,B,40);put('ex','둘레 3     반둘레 1.5',0,-.12,W,30);key(167.65,1.3)

# Manim Cairo sprites are rasterized once at oversampled resolution.
from functools import lru_cache
config.pixel_width=1440;config.pixel_height=2560
cam=Camera(background_opacity=0)
@lru_cache(None)
def sprite(spec):
 s,c,z,w,box,h=spec
 if box:
  o=cell(s,0,0,c,w,h)
  o[1].scale(min(1,z/32))
 elif '\n' in s:o=VGroup(*[t(l,0,0,c,z,w) for l in s.split('\n')]).arrange(DOWN,buff=.16)
 else:o=t(s,0,0,c,z,w)
 cam.reset();cam.capture_mobjects([o])
 img=cam.get_image().convert('RGBA');return img.crop(img.getchannel('A').getbbox())
@lru_cache(1000)
def sized(spec,w):
 a=sprite(spec);return a.resize((w,max(1,round(a.height*w/a.width))),Image.Resampling.LANCZOS)
starts=[round(k[0]*30) for k in keys]
def frame(f,res):
 idx=bisect.bisect_right(starts,f)-1
 sec,d,new,edges,v=keys[idx];_,_,old,oldedges,u=keys[max(idx-1,0)]
 q=min(1,(f-starts[idx]+1)/(30*d)) if d else 1
 q=q*q*(3-2*q)
 if q==1:old=new;oldedges=edges
 x0,y0,z=[a+(b-a)*q for a,b in zip(u,v)]
 scale=res/9
 im=Image.new('RGB',(res,round(16*scale)),bg);draw=ImageDraw.Draw(im)
 pos={};layers=[]
 for k in dict.fromkeys([*old,*new]):
  a=old.get(k,new.get(k));b=new.get(k,a)
  x=a[0]+(b[0]-a[0])*q;y=a[1]+(b[1]-a[1])*q
  if k!='title':x=(x-x0)*z;y=(y-y0)*z+1
  if sec==143 and k in ('ts','us'):y+=(1 if k=='ts' else -1)*1.34*math.sin(math.pi*q)
  x-=.2;pos[k]=(x,y)
  gain=q if k not in old else 1-q if k not in new else 1
  spec=a[2] if q<.5 else b[2]
  if sec==88 and k=='center':gain=max(0,(q-.72)/.28)
  if sec==88 and k=='R61':y+=1.05*math.sin(q*math.pi)
  if a[2]!=b[2] and a[2][0]!=b[2][0]:gain*=1-.17*math.sin(math.pi*q)
  layers.append((x,y,spec,gain*(z if k!='title' else 1)))
 if 159.3<=f/30<165:
  p=sum(math.dist(pos['T'+str(j)],pos['T'+str((j+1)%3)]) for j in range(3))/5
  layers.append((-.2,1.76,('P ≈ %.2f'%p,G,24,2.3,0,0),1))
 def pix(x,y):return round((4.5+x)*scale),round((8-y)*scale)
 for k in dict.fromkeys([*oldedges,*edges]):
  a,b,c,dash=edges.get(k,oldedges.get(k))
  x,y=pos[a];dx,dy=pos[b][0]-x,pos[b][1]-y
  gain=q if k not in oldedges else 1-q if k not in edges else 1
  if sec==88:gain=max(0,(q-.72)/.28)
  n=18 if dash else 1
  for j in range(n):
   start=j/n;end=min(gain,(j+(.58 if dash else 1))/n)
   if start<end:draw.line([pix(x+dx*start,y+dy*start),pix(x+dx*end,y+dy*end)],c,max(1,round(scale*.046)))
 a,b,s=caps[bisect.bisect_right(capstarts,f)-1]
 layers.append((-.34,-5.71,('\n'.join(textwrap.wrap(s,17,break_long_words=False)),W,28,7.05,0,0),1))
 for j,(x,y,spec,gain) in enumerate(layers):
  w=round(sprite(spec).width*gain*scale/160)
  if w<2:continue
  img=sized(spec,w);px,py=pix(x,y);left=px-w//2;top=py-img.height//2
  assert left>=0 and left+w<=res and top>=0 and top+img.height<scale*(14.98 if j==len(layers)-1 else 12.42),(f,spec,left,top,img.size)
  im.paste(img,(left,top),img)
 draw.line([pix(-3.9,5.79),pix(3.5,5.79)],NAVY,max(1,res//350))
 draw.line([pix(-3.9,5.79),pix(-3.9+7.4*f/5130,5.79)],G,max(1,res//350))
 return im
capstarts=[c[0] for c in caps]
if __name__=='__main__':
 assert starts==sorted(starts)
 if '--check' in sys.argv:
  sheet=Image.new('RGB',(1080,1440))
  for j,sec in enumerate([3,8,32,45,56,62,81,89.9,115.8,141,151.5,169]):
   sheet.paste(frame(round(sec*30),270),(270*(j%4),480*(j//4))) 
  sheet.save(root/'media/tensor01r_check.png')
  for f in range(0,5130,9):frame(f,180)
 else:
  preview='--preview' in sys.argv;w=360 if preview else 1080
  path=root/'exports'/('tensor01r_preview.mp4' if preview else 'tensor01r.mp4')
  if 'FIRST' in os.environ:path=root/'media/tensor01r_patch.mp4'
  p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*16//9}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE)
  for f in range(int(os.getenv('FIRST',0)),int(os.getenv('LAST',5130))):
   p.stdin.write(frame(f,w).tobytes())
   if f%900==0:print(f,flush=True)
  p.stdin.close();assert p.wait()==0





