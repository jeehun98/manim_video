"""Render selected stills directly through Manim's Cairo camera for visual QA."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
from manim import tempconfig
from visuals import *
TIMES={2:24,8:110,12:184,13:218,14:237,18:298,21:335,25:386,31:460,33:491,37:535,41:589}
def main():
 out=R/'qa';out.mkdir(exist_ok=True);ims=[]
 with tempconfig({'pixel_width':960,'pixel_height':540,'disable_caching':True}):
  for n,t in TIMES.items():
   os.environ['PRECISION_SNAPSHOT']=str(t);s=FilmScene();s.index=n;s.construct();s.camera.capture_mobjects(s.mobjects)
   im=Image.fromarray(s.camera.pixel_array).convert('RGB');im.save(out/f'{n:02d}.png');ims.append((n,im))
 sheet=Image.new('RGB',(1440,4*292),'#090D13');dr=ImageDraw.Draw(sheet)
 for k,(n,im) in enumerate(ims):
  x=k%3*480;y=k//3*292;sheet.paste(im.resize((480,270)),(x,y+22));dr.text((x+10,y+4),f'Scene {n:02d} / {TIMES[n]} s',fill='white')
 sheet.save(out/'contact.png');print(out/'contact.png')
if __name__=='__main__':main()
