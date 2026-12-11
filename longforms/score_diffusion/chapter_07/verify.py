"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_07_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2910
assert abs(float(probe['format']['duration'])-97)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_07/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==15
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[2,12,18,24,28,37,44,47,56,64,71,76,83,93,97]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for p in [.05,.2,.5,.8,.95]:
 assert abs(m.posterior(3,p)-p)<1e-12
 assert abs(m.mean_noise(3,p)-(2*p-1))<1e-12
 u=2*p-1
 for delta in [-1,-.1,.1,1]:assert m.loss(u+delta,p)>m.loss(u,p)
assert abs(m.posterior(4,.8)-.3512143557)<1e-8
assert abs(m.mean_noise(4,.8)-.7024287114)<1e-8
assert m.loss(0)==1 and m.loss(1)==2 and m.loss(-1)==2
error=0
for p in [.3,.7]:
 for x,y in np.random.default_rng(7).uniform([-3,-1.5],[3,1.5],(30,2)):
  def den(x,y):
   return p*np.exp(-((x+1.76)**2+y*y)/(2*.5904))+(1-p)*np.exp(-((x-1.76)**2+y*y)/(2*.5904))
  h=1e-5
  numeric=np.array([(np.log(den(x+h,y))-np.log(den(x-h,y)))/(2*h),(np.log(den(x,y+h))-np.log(den(x,y-h)))/(2*h)])
  error=max(error,float(np.max(np.abs(numeric-m.score2(x,y,p)))))
assert error<1e-7
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE.parent/'chapter_06/scene.py',HERE.parent/'chapter_00/scene.py',HERE.parent/'chapter_02/scene.py',HERE.parent/'chapter_04/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=97,frames=2910,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,conditional_posterior='passed',squared_loss_minimizer='passed',conditional_mean_at_4=float(m.mean_noise(4,.8)),network_visualization='analytic ideal - no trained network claimed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 97s, 2910 frames, 1080p30, 15 captions, full decode; gradient error',error)
