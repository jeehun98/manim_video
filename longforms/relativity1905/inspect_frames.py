import av,json
from PIL import Image
from pathlib import Path
d=json.loads(Path('timing.json').read_text(encoding='utf8'))
im=Image.new('RGB',(1440,540))
for j,(i,n) in enumerate([(0,3),(1,8),(5,29),(7,45),(10,63),(12,74)]):
 a,b,_=d['rows'][n-1]
 t=(a+b)/2-d['cuts'][i]
 with av.open(f'part{i}.mp4') as f:
  f.seek(int(t*1000000))
  img=next(v for v in f.decode(video=0) if v.time>=t).to_image()
  im.paste(img.resize((480,270)),(j%3*480,j//3*270))
im.save('check.jpg',quality=95)
