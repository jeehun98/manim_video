"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_08_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2940
assert abs(float(probe['format']['duration'])-98)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_08/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==15
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[2,11,19,28,32,39,44,51,57,66,71,77,85,94,98]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert np.allclose(m.MU,[1.6,.4]) and np.allclose(m.OBS,[1,1])
assert np.allclose(-(m.OBS-m.MU)/m.B**2,-m.EPS/m.B)
error=0;integral_error=0
# Posterior integration over actual original data, independently of the marginal score.
nodes,weights=np.polynomial.hermite.hermgauss(44)
orig=[];prior=[]
for center,component_weight in zip(m.CENTERS,m.WEIGHTS):
 for i,u in enumerate(nodes):
  for j,vv in enumerate(nodes):
   orig.append(center+.6*np.sqrt(2)*np.array([u,vv]));prior.append(component_weight*weights[i]*weights[j]/np.pi)
orig=np.array(orig);prior=np.array(prior)
for a,b in [(.8,.6),(.96,.28),(.4,np.sqrt(.84))]:
 for x,y in np.random.default_rng(8).uniform([-2,-1],[2,1],(18,2)):
  h=1e-5
  numeric=np.array([(np.log(m.mixture(x+h,y,a,b))-np.log(m.mixture(x-h,y,a,b)))/(2*h),(np.log(m.mixture(x,y+h,a,b))-np.log(m.mixture(x,y-h,a,b)))/(2*h)])
  error=max(error,float(np.max(np.abs(numeric-m.score(x,y,a,b)))))
  assert np.allclose(-m.noise_mean(x,y,a,b)/b,m.score(x,y,a,b),atol=1e-12)
  displacement=np.array([x,y])-a*orig
  weights=prior*np.exp(-np.sum(displacement**2,axis=1)/(2*b*b));weights/=weights.sum()
  integrated_score=weights@(-displacement/b**2)
  integral_error=max(integral_error,float(np.max(np.abs(integrated_score-m.score(x,y,a,b)))))
assert error<1e-7 and integral_error<2e-4,(error,integral_error)
assert np.allclose(m.score(0,0),[1.1924119241,0],atol=1e-8)
assert np.allclose(m.noise_mean(0,0),[-.7154471545,0],atol=1e-8)
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE.parent/'chapter_07/scene.py',HERE.parent/'chapter_06/scene.py',HERE.parent/'chapter_00/scene.py',HERE.parent/'chapter_02/scene.py',HERE.parent/'chapter_04/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=98,frames=2940,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,gaussian_conditional_score='passed',posterior_integral_max_abs_error=integral_error,noise_to_score_relation='passed',field_display_scale='common linear scale',network_visualization='analytic ideal - no trained network claimed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 98s, 2940 frames, 1080p30, 15 captions, full decode; gradient error',error)
