import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from animation import *
class Scene04(AnimatedScene):
 index=4
 def scene_04(self):
  precision=tx('Higher Precision',0,1.2,40,BLUE)
  representation=tx('Better Representation',0,-1,40,GOLD)
  versus=tx('vs.',0,.1,25,MUTED)
  self.at(59,Write(precision),label='정밀도 질문 제시')
  self.at(61,TransformFromCopy(precision,representation),Write(versus),label='수의 표현 방식이라는 다른 기준')
  self.at(64,precision.animate.scale(.8).set_opacity(.35),FadeOut(versus),representation.animate.move_to(p(0,.1)).scale(1.12),Write(tx('How should we represent it?',0,-2.5,28,GOLD)),label='중앙 비교 기호를 걷어내고 표현 방법에 질문의 초점 이동')
