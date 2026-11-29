"""Portrait editorial cover, reusing the video's exact concept map geometry."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from episodes.schrodmap01_mathematical_world.scene import *

class MathMapThumbnail(Scene):
 def construct(self):
  config.background_color='#0D1420'
  ivory,steel,gold='#E8E4DA','#8295AA','#BEAA78'
  self.camera.background_color='#0D1420'
  self.add(tx('QUANTUM MECHANICS  /  MATHEMATICAL STRUCTURES',0,7.05,14,steel,7.5))
  self.add(tx('하나의 방정식이\n연결하는 수학',0,5.9,47,ivory,7.5))
  self.add(eq(r'i\hbar\frac{\partial\psi}{\partial t}=\hat H\psi',y=4.4,size=38,color=gold))
  m=concept_map(list(range(13)))
  for edge in m[0]:edge.set_color(steel).set_stroke(width=1.5,opacity=.65)
  m[0][-1].set_color(gold).set_stroke(opacity=.65)
  for i,node in enumerate(m[1]):
   c=gold if i==2 else (ivory if i in [0,11,12] else steel)
   node[0].set_stroke(c,width=1.5).set_fill('#101B2A',opacity=1)
   node[1].set_color(c)
  m.scale_to_fit_height(9.05).move_to([0,-.7,0])
  self.add(m)
  self.add(Line([-3.5,-5.85,0],[3.5,-5.85,0],color=steel,stroke_width=.8).set_opacity(.45))
  self.add(tx('슈뢰딩거 방정식에서 적분가능계까지',0,-6.3,24,ivory,7.2))
  for obj in self.mobjects:
   assert obj.get_left()[0]>-4.15 and obj.get_right()[0]<4.15
   assert obj.get_bottom()[1]>-7 and obj.get_top()[1]<7.65
