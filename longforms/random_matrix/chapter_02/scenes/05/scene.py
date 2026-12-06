import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from visuals import *
class Shot05(Chapter):
 index=5
 def shot5(self):
  self.ui();self.add(ref(),mat(),ellipse(np.eye(2),color=MUTED,opacity=.3),directions())
  first=vec(Q[:,0]);second=vec(Q[:,1],c=GREEN);circle=ellipse(np.eye(2),color=BLUE);self.add(first,second,circle)
  self.play(Transform(first,vec(3*Q[:,0],c=GOLD)),Transform(circle,ellipse(A)),run_time=1.9)
  self.play(Indicate(second,color=GREEN,scale_factor=1.06),run_time=.8)
  p=[O,O+np.r_[Q[:,0]*.25,0],O+np.r_[(Q[:,0]+Q[:,1])*.25,0],O+np.r_[Q[:,1]*.25,0]]
  self.play(Create(VMobject(color=INK,stroke_width=1.2).set_points_as_corners(p[1:])),run_time=.5)
  l1=eq(r'\lambda_1=3',4.2,2.2,31,c=GOLD,w=2.5);l2=eq(r'\lambda_2=1',-.5,1.35,30,c=GREEN,w=2.5)
  self.play(FadeIn(l1),FadeIn(l2),run_time=.7)
  axis=eigenaxis();self.play(Create(axis[0]),run_time=.7)
  self.play(TransformFromCopy(l1,VGroup(axis[3],axis[4])),TransformFromCopy(l2,VGroup(axis[1],axis[2])),run_time=1.1)
  self.play(FadeIn(tx('행렬의 고유값',-4.3,-.6,22,MUTED,w=4)),run_time=.4)
