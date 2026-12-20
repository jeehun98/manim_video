from scene import *
ink(B);c.paint()
cx,cy=514,915
c.save();c.rectangle(0,462,1080,900);c.clip()
for j in range(-18,19):
 for d in [0,1]:
  a=np.linspace(-5,5,170);b=j*.22
  x,y=(a,b) if d else (b,a)
  xx,yy=transform(x,y,.43)
  path(list(zip(cx+138*(xx-1.4),cy-138*(yy-1.4))), '77b5dd',2.5 if j%2==0 else 1.4,.52 if j%2==0 else .33)
c.restore()
for dy in [1,-1]:
 g=cairo.LinearGradient(0,cy+dy*451,0,cy+dy*252)
 for v in [0,1]:g.add_color_stop_rgba(v,*rgb(B),1-v)
 c.set_source(g);c.rectangle(0,cy if dy==1 else 455,1080,460);c.fill()
dot((cx,cy),371,B);dot((cx,cy),353,'0e1e31')
c.save();c.arc(cx,cy,352,0,tau);c.clip()
def q(x,y):return cx+142*(x-1.5),cy-142*(y-1.5)
for j in range(-8,10):
 for a,b in [((j,-6),(j,9)),((-6,j),(9,j))]:
  ln(q(*a),q(*b),M if j==0 else D,3 if not j else 2,.8)
o,a,b,p=q(0,0),q(2,1),q(1,2),q(3,3)
path([o,a,p,b],X,1,.17,True)
ln(a,p,Y,6,.96,dash=True);ln(b,p,X,6,.96,dash=True)
vec(o,a,X,14);vec(o,b,Y,14);dot(o,11,W);spot(p)
for u,v,col,s in [(a[0]+67,a[1]+48,X,'(2, 1)'),(b[0]-70,b[1]-53,Y,'(1, 2)')]:
 box(u,v,153,69,'0e1e31',.94);num(u,v,s,col,54)
c.restore()
circle((cx,cy),355,'b6d4e5',4)
label(cx,149,'야코비 행렬','aac5da',47)
label(cx,281,'휘어진 공간을',W,101)
label(cx,409,'확대하면?',G,111)
num(337,1479,'J  =',W,96)
bracket(468,788,1479,134)
for j,col in enumerate([X,Y]):
 for r in range(2):num(563+j*130,1417+r*124,2 if j==r else 1,col,107)
c.get_target().flush()
im=Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX')
im.save(ex/'jacobian01_thumbnail.png')
im.resize((405,720)).save(work/'thumb.jpg',quality=96)
