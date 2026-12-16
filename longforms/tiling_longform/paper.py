import cairo as ca
from PIL import Image
ink='#17283b';blue='#164f78';gray='#53677b';paper='#fbfaf6'
def color(s):c.set_source_rgb(*(int(s[i:i+2],16)/255 for i in [1,3,5]))
def line(a,b,w=2,col=ink):
 color(col);c.set_line_width(w);c.move_to(*a);c.line_to(*b);c.stroke()
def text(x,y,s,size,col=ink,font='Times New Roman',bold=False,it=False,center=False):
 c.select_font_face(font,int(it),int(bold));c.set_font_size(size);color(col)
 a,b,w,h,_,_=c.text_extents(s)
 c.move_to(x-(a+w/2 if center else 0),y);c.show_text(s)
def point(v):
 i,j,k=v
 return (1408-46*i+46*j,532+23*i+23*j-54*k)
def face(origin,u,v,n,fill,stroke):
 def p(a,b):return point([origin[k]+a*u[k]+b*v[k] for k in range(3)])
 c.new_path();c.move_to(*p(0,0))
 for a,b in [(0,0),(n,0),(n,n),(0,n)]:c.line_to(*p(a,b))
 c.close_path();color(fill);c.fill()
 for i in range(n+1):
  for a,b in [((0,i),(n,i)),((i,0),(i,n))]:line(p(*a),p(*b),3.2 if i in [0,n] else 1.45,stroke)
def cube(x,y,z,n,fills,st):
 i,j,k=(1,0,0),(0,1,0),(0,0,1)
 face((x+n,y,z),j,k,n,fills[0],st);face((x,y+n,z),i,k,n,fills[1],st);face((x,y,z+n),i,j,n,fills[2],st)
def draw():
 color(paper);c.paint()
 text(106,147,'N U M E R I C A L    L I N E A R    A L G E B R A',29,blue,bold=True)
 line((108,185),(887,185),3)
 text(102,368,'GPU 행렬 곱셈',114,ink,'HCR Batang',True)
 text(95,535,'타일링의 원리',125,blue,'HCR Batang',True)
 text(109,635,'Matrix Multiplication & Data Movement',46,gray,it=True)
 line((110,708),(886,708),1.8,gray)
 text(111,865,'Q',89,it=True);text(196,865,'=',82);text(277,865,'Θ',88)
 text(361,879,'(',137);text(511,803,'N³',76,it=True,center=True)
 line((426,828),(596,828),3.4);text(510,913,'√S',75,font='Cambria Math',center=True)
 text(619,865,'+',80);text(700,865,'N²',83,it=True);text(806,879,')',137)
 cube(0,0,0,8,['#eaf0f4','#dae3ea','#f7f9fa'],gray)
 cube(4,4,4,4,['#497ca0','#285d84','#9abbd2'],'#102f4b')
 for a,b in [((1040,284),(1408,468)),((1408,468),(1776,284)),((1408,468),(1408,900))]:line(a,b,3.4,ink)
 text(1010,759,'i',54,it=True);text(1790,759,'j',54,it=True);text(1395,76,'k',54,it=True)
 text(1408,997,'Fig. 1    —    8³ = 8 × 4³',45,ink,it=True,center=True)
for svg in [True,False]:
 surf=ca.SVGSurface('tiling_paper.svg',1920,1080) if svg else ca.ImageSurface(ca.FORMAT_RGB24,3840,2160)
 c=ca.Context(surf);c.set_line_join(ca.LINE_JOIN_ROUND)
 if not svg:c.scale(2,2)
 draw()
 if not svg:
  im=Image.frombuffer('RGB',(3840,2160),surf.get_data(),'raw','BGRX',0,1)
  im.resize((1920,1080),Image.Resampling.LANCZOS).save('tiling_paper.png')
  im.resize((896,504),Image.Resampling.LANCZOS).save('sample_paper.png')
 surf.finish()

