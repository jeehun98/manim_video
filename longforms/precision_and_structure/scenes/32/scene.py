import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from animation import *
class Scene32(AnimatedScene):
 index=32
 def scene_32(self):
  strings=['AB'*12,word(7)[:24]];rows=[]
  for s,y in zip(strings,[1.2,-.7]):
   reference=strip(s,0,y,11.5,.65).set_stroke(opacity=.38).set_fill(opacity=.035)
   moving=strip(s,0,y,11.5,.65)
   self.add(reference);rows.append(moving)
  self.reveal(465,*rows,tx('Periodic',-4.8,2.05,23,MUTED,w=2),tx('Fibonacci',-4.5,.15,23,MUTED,w=3),label='고정된 색상 윤곽과 이동할 두 배열을 겹쳐 비교')
  shift=2*11.5/24
  self.at(469,*[row.animate.shift(RIGHT*shift) for row in rows],label='같은 두 층 길이만큼 이동: 위는 고정 윤곽과 맞고 아래는 일부 불일치')
  mismatches=VGroup()
  for k in range(2,24):
   if strings[1][k]!=strings[1][k-2]:
    x=-11.5/2+(k+.5)*11.5/24
    mismatches.add(Line(p(x-.16,-.19),p(x+.16,-.19),color=RED,stroke_width=3))
  window=DashedVMobject(Rectangle(width=4.8,height=1.1,color=INK).move_to(p(0,-.7)))
  self.at(473,Create(window),LaggedStart(*[Create(m) for m in mismatches],lag_ratio=.12),rows[0].animate.set_stroke(opacity=.35).set_fill(opacity=.04),label='아래 배열의 대응하지 않는 위치를 표시하고 유한 계산 창 선택')
  self.at(476,window.animate.stretch(.75,0),Write(tx('Infinite structure → Finite model',0,-2.25,29,GREEN)),Write(self.foot('윤곽: 이동 전 배열 · 붉은 표시: 불일치 · 화면은 무한 구조의 유한 부분')),label='공간 주기와 유한 계산 영역을 구별')
