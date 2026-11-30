import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from animation import *
class Scene21(AnimatedScene):
 index=21
 def scene_21(self):
  rows=[
   (math.sqrt(2),r'\sqrt{2}=1+\cfrac{1}{2+\cfrac{1}{2+\ddots}}',[1,2,2],[('1',0),('2',1),('2',2)],324,327),
   (math.sqrt(3),r'\sqrt{3}=1+\cfrac{1}{1+\cfrac{1}{2+\ddots}}',[1,1,2],[('1',0),('1',2),('2',0)],330,333),
   (PHI,r'\varphi=1+\cfrac{1}{1+\cfrac{1}{1+\ddots}}',[1,1,1],[('1',0),('1',2),('1',4)],336,338),
  ]
  for k,(ratio,tex,counts,indices,a,b) in enumerate(rows):
   y=1.45-k*1.6;geometry=partition_view(ratio,5,x=-4,y=y,width=2.4,height=1.1)
   digits=VGroup(*[eq(str(v),-4.8+j*.8,y-.73,23,[BLUE,GREEN,GOLD][j]) for j,v in enumerate(counts)])
   formula=MathTex(tex,substrings_to_isolate=['1','2'],font_size=32,color=INK)
   if formula.width>7.2:formula.scale_to_fit_width(7.2)
   formula.move_to(p(2,y));targets=[]
   for j,(value,n) in enumerate(indices):
    matches=[formula.id_to_vgroup_dict[match_id] for tex,match_id in formula.matched_strings_and_ids if tex==value]
    part=matches[n]
    targets.append(part.copy().set_color([BLUE,GREEN,GOLD][j]));part.set_opacity(0)
   self.at(a,Create(geometry),LaggedStart(*[FadeIn(m) for m in digits],lag_ratio=.3),label='각 분할 묶음에서 제거한 정사각형 수를 기록')
   self.at(b,Write(formula),LaggedStart(*[TransformFromCopy(digit,target) for digit,target in zip(digits,targets)],lag_ratio=.25),Create(arrow((-2.5,y),(-1.3,y),GREEN)),label='분할 개수의 숫자를 해당 연분수 계수 자리로 직접 이동')
  self.add(self.foot('같은 색: 정사각형 제거 개수 ↔ 연분수 계수',GREEN))
