import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from visuals import *
class Shot08(Chapter):
 index=8
 def shot8(self):
  self.camera.frame.move_to([32,0,0]);comp=comparisons();self.add(comp);self.ui()
  self.play(LaggedStart(*[Indicate(comp[i][1],color=GOLD,scale_factor=1.04) for i in range(3)],lag_ratio=.15),run_time=1.2)
  question=tx('서로 다른 공간 변환을 어떻게 비교할까?',32,2.6,30,w=12)
  self.play(FadeOut(VGroup(*[comp[i][0] for i in range(3)])),FadeIn(question),run_time=.7)
  self.wait(.6)
  o=np.array([32,-.25,0]);ref=reference(o,7.5,4.5);rays=VGroup(*[arrow(o,o+[2*np.cos(t),2*np.sin(t),0],BLUE) for t in np.linspace(0,2*np.pi,10,endpoint=False)])
  self.play(FadeOut(comp),FadeIn(ref),FadeIn(rays),run_time=1.3)
  self.play(self.cam(32,0,13.2),run_time=.7)
