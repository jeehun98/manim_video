import os,sys,json,textwrap
from pathlib import Path
from manim import *
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from longforms.tensor_geometry.chapter_04.scene import label,node,edge,pt,B,G,M,W,NAVY
config.frame_width,config.frame_height=9,16
config.pixel_width=int(os.getenv('VIDEO_WIDTH',1080));config.pixel_height=config.pixel_width*16//9
config.frame_rate=30
config.max_files_cached=250
V='#C7A0FF';S='#A5B8CB';cols=[B,M,V]
caps=json.loads((D/'timing.json').read_text(encoding='utf8'))['captions']
def t(s,y,x=0,c=W,z=32,w=7.35):
 o=label(s,pt(x,y),z,c,'Malgun Gothic' if any('가'<=i<='힣' for i in s) else 'Cambria Math')
 if o.width>w:o.scale_to_fit_width(w)
 return o
def cell(s,x,y,c,w=1.4,h=1):
 return VGroup(RoundedRectangle(width=w,height=h,corner_radius=.1,color=c,stroke_width=2,fill_color=NAVY,fill_opacity=1).move_to(pt(x,y)),t(s,y,x,c,32,w-.14))
def tri(mode=0,x=0,y=2.4,r=2.45,dx=0):
 p=[pt(x+dx,y+.866*r),pt(x-r,y-.866*r),pt(x+r,y-.866*r)]
 a=VGroup()
 for i,(c,s) in enumerate(zip([M,V,B],['j','k','i'])):
  u,v=p[i],p[(i+1)%3]
  a.add(edge(u,v,B if mode in (0,2) else c,mode==2))
  if mode!=2:
   q=(u+v)/2+[(-.45,0,.45)[i],(-.48 if i==1 else .15),0]
   a.add(t('1' if mode==0 else s,q[1],q[0],G if mode==0 else c,33))
 for i,q in enumerate(p):
  a.add(cell(['A (i, j)','B (j, k)','C (i, k)'][i],*q[:2],cols[i],1.7,.85) if mode==1 else node(q,'ℓ' if mode==2 else '',B,.4) if mode else Dot(q,.14,color=B))
 return a
def matrix(l,x,y,on=False):
 a=VGroup()
 for i in range(4):
  a.add(cell(l+'₁₁ ₁₂ ₂₁ ₂₂'.split()[i],x+(i%2-.5)*1.2,y+(.5-i//2)*1.08,G if on and i in (0,3) else cols['abc'.index(l)],1.12,1))
 return a
def down(y):return Arrow(pt(0,y+.54),pt(0,y-.54),buff=0,color=S,stroke_width=3)
def stage(i):
 f=i
 if i<4:
  return '둘레와 반둘레',tri(),t('3   ÷   1.5   =   2',-1.25,c=G,z=51),t(['한 변의 길이  1','두 길이의 비율','행렬 곱셈의 최소 횟수는?','기하학과 계산의 연결'][i],-3)
 if i<7:
  return '행렬 곱셈',matrix('a',-2,3.5),t('×',3.5,z=44),matrix('b',2,3.5),down(1.35),matrix('c',0,-.8),t(['C = AB','A (i, j)     B (j, k)','Cᵢₖ = ∑ⱼ Aᵢⱼ Bⱼₖ'][i-4],-3,c=G,z=43)
 if i<15:
  return '세 변에 하나씩 공유하는 인덱스',tri(1),t(['A ↔ B','j      k      i','공유 비용','거리  ×  정보량','d × log₂ n','독립적인 세 관계','i, j, k ∈ {1, …, n}','log₂ n + log₂ n + log₂ n'][i-7],-1.4,c=S),t(['j','서로 독립인 세 인덱스','한 변의 길이  1','d = 1','log₂ n','세 비용의 합','한 변마다  log₂ n','3 log₂ n'][i-7],-3,c=G,z=44)
 if i<20:
  return '스트라센의 2 × 2 곱셈',matrix('a',-2,3.75,i>15),matrix('b',2,3.75,i>15),t('×',3.75,z=40),t('M₁ = (a₁₁ + a₂₂)(b₁₁ + b₂₂)' if i>=17 else 'a₁₁ + a₂₂       b₁₁ + b₂₂' if i==16 else '두 입력 행렬',1.62,c=G,z=37),down(.49),matrix('c',0,-1.25,i>=18),t(['하나의 곱을 어디에 쓸까?','두 대각합','곱셈 한 번','두 대각 원소에 기여','c₁₁ = M₁ + ⋯      c₂₂ = M₁ + ⋯'][i-15],-3.4,c=G)
 if i<26:
  return '곱셈 한 번과 랭크 1',cell('uℓ(A)',-2,4,B,2.5),cell('vℓ(B)',2,4,M,2.5),t('×',4,z=47),down(2.75),cell('uℓ(A) vℓ(B) wℓ',0,1.4,V,5),t('출력에 분배',.18,c=S,z=26),t(['입력별 선형결합','한 번 곱한 뒤 분배','uℓ ⊗ vℓ ⊗ wℓ','T = ∑ℓ uℓ ⊗ vℓ ⊗ wℓ','rank(T) = min r','최소 항의 수 = 최소 곱셈 횟수'][i-20],-1.42,c=G,z=39),t('쌍선형 알고리즘',-3,c=S,z=26)
 if i<31:
  a=VGroup()
  for j,s in enumerate(['₁','₂','₃','ᵣ']):
   y=3.35-1.16*j-(.48 if j==3 else 0)
   a.add(t(['1','2','3','r'][j],y,-3.25))
   for k,l in enumerate('uvw'):a.add(cell(l+s,-1.82+2.24*k,y,cols[k],1.9))
  a.add(t('⋯',.21,c=S,z=20))
  a.add(SurroundingRectangle(VGroup(*a[4*((i-26)%4):4*((i-26)%4)+4]),color=G,buff=.09))
  return '같은 번호가 고르는 세 벡터',t('ℓ        입력 A       입력 B       출력 C',4.68,c=S,z=26),a,t('Rℓ = uℓ ⊗ vℓ ⊗ wℓ',-2.1,c=G,z=40),t('T = R₁ + R₂ + ⋯ + Rᵣ',-3.45)
 if i<35:
  return '하나의 공통 인덱스',tri(2),t('ℓ = 1, …, r',2,c=G,z=33),t(['세 지점에서 같은 번호','eℓ ↦ uℓ      eℓ ↦ vℓ      eℓ ↦ wℓ','반둘레  ×  정보량','(3 / 2) × log₂ r'][i-31],-1.25),t(['∑ℓ eℓ ⊗ eℓ ⊗ eℓ','∑ℓ uℓ ⊗ vℓ ⊗ wℓ','공동 볼록성 조건 아래','1.5 log₂ r'][i-31],-3,c=G,z=39)
 if i<39:
  return '국소 선형변환과 비용',tri(2,y=3.65,r=1.45),down(1.35),t('비용 증가 불가',1.32,1.94,S,24),tri(1,y=-.73,r=1.22),t(['출발 비용  ≥  결과 비용','1.5 log₂ r  ≥  3 log₂ n','log₂ r  ≥  2 log₂ n','r ≥ n²'][i-35],-3.48,c=G,z=46)
 if i<42:
  n=[2,4,8][i-39]
  return '쌍선형 곱셈 횟수',t(f'n = {n}',4.3,z=45),t(f'기본 알고리즘     n³ = {n**3}',2.9,c=B),Rectangle(width=6.4,height=.53,color=B,fill_opacity=.8).move_to(pt(0,1.94)),t(f'기하학적 하한     n² = {n**2}',.58,c=M),Rectangle(width=6.4/n,height=.53,color=M,fill_opacity=.8).move_to(pt(-3.2+3.2/n,-.4)),t('n² ≤ r ≤ n³',-2,c=G,z=48),t('r 은 최소 곱셈 횟수',-3.3,c=S,z=27)
 if i<47:
  return '비용의 비율이 결정하는 지수',tri(0,y=2.6,r=1.85,dx=[0,0,0,-1.5,1.6][i-42]) if i<45 else shape(i),t('거리의 합 P     비트당 비용 D',-.45,c=S,z=27),t(['P log₂ n ≤ D log₂ r','log₂ r ≥ (P / D) log₂ n','r ≥ nᵅ    (α = P / D)','D = P / 2','P / (P / 2) = 2'][i-42],-1.96,c=G,z=42),t('유클리드 삼각형' if i>44 else 'D > 0',-3.45,z=27)
 return '삼각형으로 얻은 계산의 하한',tri(1),t(['3 log₂ n ≤ 1.5 log₂ r','둘레와 반둘레','쌍선형 곱셈 횟수','P / (P / 2) = 2'][i-47],-1.23,c=S),t('r ≥ n²',-3,c=G,z=62)
def shape(i):
 return Polygon(pt(-1.9 if i==45 else 2.2,4.7),pt(-2.75,.7),pt(2.75,.7),color=B,fill_opacity=.08)


def layout(i):
 a,b,s=caps[i]
 h,*items=stage(i)
 body=VGroup(*items).shift(LEFT*.2)
 head=VGroup(t(h,6.15,-.2,W,33),Line(pt(-3.9,5.47),pt(3.5,5.47),color=NAVY),Line(pt(-3.9,5.47),pt(-3.9+7.4*(i+1)/51,5.47),color=G))
 sub=VGroup(*[t(l,0,c=W,z=28,w=7.05) for l in textwrap.wrap(s,17,break_long_words=False)]).arrange(DOWN,buff=.15).move_to(pt(-.34,-5.67))
 assert sub.get_bottom()[1]>-6.8 and sub.get_top()[1]<-4.6 and body.get_bottom()[1]>-4.44 and body.get_top()[1]<5.37 and body.get_left()[0]>-4.38 and body.get_right()[0]<4.1,(i,body.get_corner(UR),sub.height)
 return head,body,sub
class TriangleShort(Scene):
 def construct(self):
  prev=None
  for i,(a,b,s) in enumerate(caps):
   head,body,sub=layout(i)
   self.clear();self.add(head,sub)
   if i in [0,4,7,15,20,26,31,35,39,42,47]:
    self.play(LaggedStart(*[FadeIn(o,shift=UP*.2) for o in body],lag_ratio=.32),run_time=1.6)
   elif i in [45,46]:
    self.add(*body[1:],prev[0]);self.play(ReplacementTransform(prev[0],body[0]),run_time=1.5)
   else:
    k=next((j for j,(x,y) in enumerate(zip(prev,body)) if x.points.shape!=y.points.shape or not np.array_equal(x.get_all_points(),y.get_all_points())),len(body)-1)
    self.add(*body[:k]);self.play(FadeIn(body[k:],shift=UP*.18),run_time=.6)
   if i in [1,8,12,18,31,40,48]:
    focus=body[0] if i!=18 else body[4]
    self.play(Indicate(focus,color=G,scale_factor=1.035),run_time=1)
   self.wait((b-round(self.time*30)+.01)/30,frozen_frame=True)
   prev=body
  assert round(self.time*30)==5340
if __name__=='__main__':
 from PIL import Image
 config.pixel_width=270;config.pixel_height=480
 cam=Camera();sheet=Image.new('RGB',(1080,960))
 ids=[0,6,14,19,29,32,37,44]
 for i in range(len(caps)):
  objs=layout(i)
  if i in ids:
   j=ids.index(i);cam.reset();cam.capture_mobjects(list(objs));sheet.paste(cam.get_image(),(270*(j%4),480*(j//4)))
 sheet.save(D.parents[1]/'media/tensor01_check.png')



