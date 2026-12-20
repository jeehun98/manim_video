from scene import *
ink(B);c.paint()
txt(520,182,'주코프스키 변환',42,Y)
ln((115,182),(303,182),D,2);ln((737,182),(925,182),D,2)
txt(520,330,'복소함수 하나로',103,light)
txt(520,464,'원이 날개가 된다',105,light)
for y,s,m in [(824,167,0),(1420,205,1)]:
 c.save();c.rectangle(0,y-264,1080,528);c.clip()
 o=(547,y+24)
 A,_=flow_data(C,.38,m)
 for j,z in enumerate(A):
  clr=Y if j==15 else '568db1'
  trace(o,s,z,clr,6 if j==15 else 3,.98 if j==15 else .8)
  if j==15:point(coord(o,s,z[147]),G,12)
 z=outline(C,R0,m)
 trace(o,s,z,slate,fill=True);trace(o,s,z,light,6)
 c.restore()
box(530,1145,492,156,B,1)
mapping(1143)
Image.frombytes('RGB',(1080,1920),buf.tobytes(),'raw','BGRX').save(root/'exports/complexflow02_thumbnail.png')
