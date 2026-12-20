import av,json
from PIL import Image
from pathlib import Path
data=json.loads(Path('timing.json').read_text(encoding='utf8'))
out=Image.new('RGB',(1440,1080))
def read(f,i):
 v=f.streams.video[0]
 f.seek(int(i/30/v.time_base),stream=v)
 for p in f.decode(v):
  if round(p.time*30)>=i:
   assert round(p.time*30)==i
   return p.to_image().resize((480,270))
with av.open('../../exports/순수_혼합_롱폼.mp4') as f:
 for k,i in enumerate([11,24,25,35,43,62,74,84,93,105,115,128]):
  a,b,c=data['subs'][i-1];pic=read(f,round((a+.64*(b-a))*30))
  out.paste(pic,(k%3*480,k//3*270))
 for j,t in enumerate(data['cuts'][:-1]):
  pic=read(f,round(t*30))
  assert pic.crop((0,0,480,45)).convert('L').getextrema()[1]>140,j
out.save('check.jpg',quality=95)
