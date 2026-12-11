"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_02_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2580
assert abs(float(probe['format']['duration'])-86)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_02/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==14
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[4,14,17,24,32,35,45,50,55,66,69,76,82,86]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
# Check the score identity, stable Gaussian corruption, and normalization invariance.
for x,y in np.random.default_rng(29).uniform([-4,-2],[4,2],(100,2)):
 assert np.allclose(m.score(x,y),m.gradient(x,y)/m.density(x,y),rtol=1e-11,atol=1e-11)
 assert np.allclose(m.score(x,y,alpha=0,noise_std=1),[-x,-y])
 h=1e-5
 for c in [.5,1.,2.]:
  numeric=np.array([(np.log(c*m.density(x+h,y))-np.log(c*m.density(x-h,y)))/(2*h),(np.log(c*m.density(x,y+h))-np.log(c*m.density(x,y-h)))/(2*h)])
  assert np.allclose(numeric,m.score(x,y),atol=1e-7)
for x in [-4,-2,0,2,4]:assert np.allclose(m.deriv(x)/m.normal(x),-x)
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE.parent/'chapter_00/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=86,frames=2580,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,score_identity='passed',normalization_invariance='passed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 86s, 2580 frames, 1080p30, 14 captions, full decode; gradient error',error)
