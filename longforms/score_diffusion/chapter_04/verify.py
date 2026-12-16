"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_04_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2220
assert abs(float(probe['format']['duration'])-74)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_04/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==11
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[3,12,19,25,29,39,45,52,58,70,74]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
# Analytic convolution, normalization, and the standard-normal endpoint.
assert m.X0.shape==(600,2) and m.EPSILON.shape==m.X0.shape
assert np.array_equal(m.forward(0),m.X0)
assert np.array_equal(m.forward(1),m.EPSILON)
assert not np.array_equal(m.NEW_NOISE,m.EPSILON[:180])
u=np.arange(-60,60,.01)
for sigma in [0,.3,.8,1.5,3,6]:
 assert abs(np.sum(m.marginal(u,noise=sigma))*.01-1)<1e-7
for r in [0,.25,.5,.8,1]:
 a,b=m.coefficients(r)
 assert np.allclose(a*a+b*b,1)
 assert abs(np.sum(m.forward_marginal(u,r))*.01-1)<1e-7
 if r==1:assert np.allclose(m.forward_marginal(u,r),m.previous.normal(u))
 for x in [-3,-1,0,1.6,4]:
  h=1e-5
  derivative=(np.log(m.forward_marginal(x+h,r))-np.log(m.forward_marginal(x-h,r)))/(2*h)
  assert abs(derivative-m.score(x,0,a,b)[0])<1e-7
for y in [-3,-1,0,2,4]:
 kernel=np.exp(-(y-u)**2/(2*.8**2))/(np.sqrt(2*np.pi)*.8)
 assert abs(np.sum(m.marginal(u)*kernel)*.01-m.marginal(y,noise=.8))<1e-8
shown=m.additive(1.5)
assert np.min(-3.8+shown[:,0]*1.32*.36)>-7.4 and np.max(-3.8+shown[:,0]*1.32*.36)<0
assert np.min(.65+shown[:,1]*.36)>-2.875 and np.max(.65+shown[:,1]*.36)<3
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE.parent/'chapter_00/scene.py',HERE.parent/'chapter_02/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=74,frames=2220,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,convolution='passed',density_normalization='passed',standard_normal_endpoint='passed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 74s, 2220 frames, 1080p30, 11 captions, full decode; gradient error',error)
