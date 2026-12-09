"""Exact sine rectangle geometry, extracted unchanged from the rendered introduction."""
import numpy as np
from manim import *
from quantum_series.shared.theme import text
A,B=np.pi/6,np.pi/3
INK='#E8E8E5';DIM='#7F8790';BLUE='#3478D5';RED='#E44D52';GOLD='#D7B75C'
def txt(s,x=0,y=0,size=28,color=INK):return text(s,x,y,size,color)
def eq(s,x=0,y=0,size=38,color=INK):return MathTex(s,font_size=size,color=color).move_to([x,y,0])
def pt(z,t=1,x=0,y=.15,scale=4.0):
 w=(1-t)*z+t*np.sin(z)
 # A common translation and isotropic scale for both source and image.
 return np.array([x+scale*(w.real-.95),y+scale*(w.imag-.52),0])
def curve(zs,t=1,x=0,y=.15,scale=4,color=INK,width=2):
 return VMobject(color=color,stroke_width=width).set_points_as_corners([pt(z,t,x,y,scale) for z in zs])
def edges(t=1,x=0,scale=4):
 return VGroup(curve(np.linspace(A,B,50)+0j,t,x,scale=scale,color=BLUE,width=4),curve(np.linspace(A,B,50)+1j,t,x,scale=scale,color=RED,width=4),curve(A+1j*np.linspace(0,1,70),t,x,scale=scale,color=DIM),curve(B+1j*np.linspace(0,1,70),t,x,scale=scale,color=DIM))
def region(t=1,x=0,scale=4):
 zs=np.r_[np.linspace(A,B,40)+0j,B+1j*np.linspace(0,1,60),np.linspace(B,A,40)+1j,A+1j*np.linspace(1,0,60)]
 return Polygon(*[pt(z,t,x,scale=scale) for z in zs],stroke_width=0,fill_color='#B7B9BC',fill_opacity=.07)
def mesh(t=1,x=0,scale=4,heat=True):
 g=VGroup()
 if heat:
  for k in range(72):
   lo,hi=k/72,(k+1)/72
   zs=np.r_[np.linspace(A,B,13)+lo*1j,np.linspace(B,A,13)+hi*1j]
   col=interpolate_color(ManimColor(BLUE),ManimColor(RED),(lo+hi)/2)
   g.add(Polygon(*[pt(z,t,x,scale=scale) for z in zs],fill_color=col,fill_opacity=.87,stroke_color=col,stroke_width=.45))
 for yy in np.linspace(0,1,9):g.add(curve(np.linspace(A,B,70)+1j*yy,t,x,scale=scale,color='#D5D9DF',width=1.1))
 for xx in np.linspace(A,B,7):g.add(curve(xx+1j*np.linspace(0,1,80),t,x,scale=scale,color='#B4C1D2',width=.9))
 return g

def background():
 return VGroup(*[Line([x,-2.8,0],[x,3.05,0],color='#252B32',stroke_width=.6) for x in np.arange(-7,7.1,.7)],*[Line([-7,y,0],[7,y,0],color='#252B32',stroke_width=.6) for y in np.arange(-2.8,3.1,.7)])
def walls(x=0,scale=4):
 g=VGroup()
 for xx in [A,B]:
  for yy in np.linspace(.12,.88,6):
   z=xx+1j*yy;p=pt(z,x=x,scale=scale);d=np.cos(z);v=np.array([d.real,d.imag,0]);v=v/np.linalg.norm(v)*.12
   g.add(Line(p-v,p+v,color=DIM,stroke_width=1.5))
 return g

def boundary_labels(x=0,scale=4):
 e=edges(x=x,scale=scale)
 low=pt((A+B)/2,x=x,scale=scale); high=pt((A+B)/2+1j,x=x,scale=scale)
 return VGroup(txt('0°C',low[0],low[1]-.33,26,BLUE),txt('100°C',high[0],high[1]+.35,26,RED),txt('단열',x-2.1,.15,25,DIM),txt('단열',x+2.35,.1,25,DIM))

