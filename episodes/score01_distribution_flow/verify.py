"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
video=ROOT/'exports/score01.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1080,1920)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==5070
assert abs(float(probe['format']['duration'])-169)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score01/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-4 and r<=3.55 and b>=-7 and t<=-4.5
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==29
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[4,10,14,20,22,28,36,40,47,53,57,62,69,74,79,85,91,96,102,107,118,123,129,134,139,147,153,159,169]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.config.frame_width==9 and m.config.frame_height==16
assert m.ASCENT[-1,:,1].var()<1e-8
assert m.ASCENT[0,:,1].var()>.2
error=0
for r in [0,.36,.8,.995]:
 for x,y in np.random.default_rng(17).uniform([-3,-1],[3,1],(12,2)):
  a=np.sqrt(1-r);var=.36*(1-r)+r
  def density(q):return sum(w*np.exp(-np.sum((q-np.array([a*center,0]))**2)/(2*var))/(2*np.pi*var) for w,center in [(.3,-2.2),(.7,2.2)])
  q=np.array([x,y]);h=1e-5;numeric=[]
  for j in range(2):
   d=np.zeros(2);d[j]=h;numeric.append((np.log(density(q+d))-np.log(density(q-d)))/(2*h))
  error=max(error,float(np.max(abs(numeric-m.score(q,r)))))
assert error<1e-7,error
for p in [.5,.8]:
 def loss(u):return p*(u-1)**2+(1-p)*(u+1)**2
 optimum=2*p-1
 assert all(loss(optimum)<loss(optimum+delta) for delta in [-1,-.1,.1,1])
assert np.allclose(.8*np.array([2,.5])+.6*np.array([-1,1]),[1,1])
# Reuse the already audited actual model and generated trajectories without retraining.
prior=json.loads((ROOT/'longforms/score_diffusion/chapter_10/verification.json').read_text(encoding='utf-8'))
for f in ['generation.npz','weights.npz']:
 target=ROOT/'longforms/score_diffusion/chapter_10'/f
 key=str(target.relative_to(ROOT))
 assert hashlib.sha256(target.read_bytes()).hexdigest()==prior['sha256'][key]
assert np.array_equal(m.GEN['initial'][:320],m.GEN['trajectory'][0])
assert np.array_equal(m.GEN['generated'][:320],m.GEN['trajectory'][-1])
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=900:340:60:1470,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',*[ROOT/f'longforms/score_diffusion/chapter_{i:02}/scene.py' for i in [0,2,4,6,7,8,9,10,11]],ROOT/'longforms/score_diffusion/chapter_10/generation.npz',ROOT/'longforms/score_diffusion/chapter_10/weights.npz',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=169,frames=5070,resolution=[1080,1920],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,score_max_abs_error=error,actual_neural_generation='reused verified chapter 10 weights and trajectories',caption_layout=dict(center=[-.2,-5.8],bottom_limit=-7,right_limit=3.55),image_transition='explicit concept illustration, not image model output',sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 169s, 5070 frames, 1080x1920 30fps, 29 captions, full decode; score error',error)
