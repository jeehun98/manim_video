"""Execute choreography without encoding; inspect every timeline and end state."""
import argparse,json,runpy
from PIL import Image,ImageDraw
from manim import tempconfig
from animation import *

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--scenes',default=','.join(map(str,range(1,42))));args=parser.parse_args()
 qa=R/'qa/animation';qa.mkdir(parents=True,exist_ok=True);images=[]
 with tempconfig({'dry_run':True,'pixel_width':854,'pixel_height':480,'frame_rate':30,'verbosity':'ERROR','progress_bar':'none','media_dir':str(R/'../../media/precision_and_structure/preflight_animation')}):
  for n in map(int,args.scenes.split(',')):
   cls=runpy.run_path(str(R/f'scenes/{n:02d}/scene.py'))[f'Scene{n:02d}']
   scene=cls(skip_animations=True);scene.render()
   scene.update_mobjects(0);scene.camera.capture_mobjects(scene.mobjects)
   im=Image.fromarray(scene.camera.pixel_array).convert('RGB');im.save(qa/f'{n:02}.png');images.append((n,im))
   print('TIMELINE',n,'OK',flush=True)
 rows=(len(images)+3)//4;sheet=Image.new('RGB',(1280,rows*200),BG);d=ImageDraw.Draw(sheet)
 for k,(n,im) in enumerate(images):
  x=k%4*320;y=k//4*200;sheet.paste(im.resize((320,180)),(x,y+20));d.text((x+6,y+3),f'Scene {n:02}',fill='white')
 sheet.save(qa/'contact.png')
if __name__=='__main__':main()
