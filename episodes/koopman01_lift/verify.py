from pathlib import Path
import subprocess,json
import numpy as np
from PIL import ImageFont,Image
import av
from prepare import display
from scene import base,lifted,seed,K
from scipy.integrate import solve_ivp
times=np.linspace(0,1.42,143)
xyz=np.array([lifted(t) for t in times])
xy=np.array([base(t) for t in times])
err=np.max(abs(xyz[:,:,:2]-xy))
height_err=np.max(abs(xyz[:,:,2]-xyz[:,:,0]**2))
assert err<1e-12 and height_err<1e-12
for j,pt in enumerate(seed):
 sol=solve_ivp(lambda t,w:[-w[0],-3*w[1]+w[0]**2],(0,times[-1]),pt,t_eval=times,rtol=1e-11,atol=1e-13)
 assert sol.success and np.max(abs(sol.y.T-xy[:,j]))<1e-10
print('Projection and surface residuals',err,height_err)
here=Path(__file__).resolve().parent
root=here.parents[1]
video=root/'exports/koopman01.mp4'
src=root/'exports/쿠프만.mp3'
meta=json.loads((here/'timing.json').read_text(encoding='utf8'))
rows=meta['sentences']
caps=meta['captions_ms']
font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',48)
assert len(rows)==28 and len(caps)==67
assert all(b<=c for (_,b,_),(c,_,_) in zip(caps,caps[1:]))
assert all(len(s.splitlines())<=2 and max(map(font.getlength,s.splitlines()))<847 for _,_,s in caps)
assert [j[0]-i[1] for i,j in zip(caps,caps[1:]) if j[0]-i[1]>1]==[500,1000,1500,1500,2500,3000,500,1000,1500]
for row in rows:
 c=[(a,b,s) for a,b,s in caps if a>=row['start_ms'] and b<=row['end_ms']]
 assert c[0][0]==row['start_ms'] and c[-1][1]==row['end_ms']
 assert ' '.join(' '.join(s.split()) for _,_,s in c)==display(row['text'])
print('Captions OK',max(font.getlength(l) for _,_,s in caps for l in s.splitlines()),flush=True)
with av.open(str(video)) as file:
 v=file.streams.video[0];a=file.streams.audio[0]
 print(v.width,v.height,v.average_rate,v.frames,v.duration*v.time_base,float(a.duration*a.time_base))
 assert (v.width,v.height,v.average_rate,v.frames)==(1080,1920,30,5399)
 assert v.duration*v.time_base*30==5399 and abs(a.duration*a.time_base-179.95)<.05
 assert v.start_time==a.start_time==0
 sheet=Image.new('RGB',(4*225,400*2))
 for i,t in enumerate([34,69,92,98,101,106,138,166]):
  file.seek(int(t/v.time_base),stream=v)
  fr=next(f for f in file.decode(v) if f.time>=t)
  sheet.paste(fr.to_image().resize((225,400)),(225*(i%4),400*(i//4)))
 sheet.save(root/'media/koopman01/check.jpg',quality=94)
def pcm(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vn','-ac','1','-ar','16000','-f','f32le','-']),'<f4')
x,y=pcm(src),pcm(video)
m=min(len(x),len(y))
assert abs(m/16000-179.95)<.05
corr=np.corrcoef(x[:m],y[:m])[0,1]
print('audio correlation',corr)
assert corr>.99
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-f','null','-'],check=True)
print('Full decode passed')
