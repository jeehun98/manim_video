import numpy as np,subprocess as sp,json
from pathlib import Path
from PIL import Image
import av
out=Path('../../../exports/양자순간이동.mp4')
def samples(file):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(file),'-vn','-ar','8000','-ac','1','-f','f32le','-']),dtype='<f4')
x,y=map(samples,[out.with_suffix('.mp3'),out])
scores=[float(np.corrcoef(x[i*8000:(i+6)*8000],y[i*8000:(i+6)*8000])[0,1]) for i in (0,85,172)]
print(scores)
assert min(scores)>.97
p=Path('verification.json');d=json.loads(p.read_text());d['audio_correlation']=scores;p.write_text(json.dumps(d,indent=2))
im=Image.new('RGB',(1080,480))
with av.open(str(out)) as video:
 for i,t in enumerate([74,135,141.49,178.4]):
  video.seek(int(t*1e6))
  im.paste(next(f for f in video.decode(video=0) if f.time>=t).to_image().resize((270,480)),(270*i,0))
im.save('focus.jpg',quality=94)
