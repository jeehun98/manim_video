"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_05_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==1800
assert abs(float(probe['format']['duration'])-60)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_05/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==9
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[3,11,15,25,31,40,44,55,60]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
# Check time-dependent density and fixed-position score independently.
probe=m.PROBE.copy();checkpoint=[]
for r in [0,.25,.5,.6,.75,.9,1]:
 v=m.s_at(probe,r)
 h=1e-5;x,y=probe
 numeric=np.array([(np.log(m.timed_density(x+h,y,r))-np.log(m.timed_density(x-h,y,r)))/(2*h),(np.log(m.timed_density(x,y+h,r))-np.log(m.timed_density(x,y-h,r)))/(2*h)])
 assert np.allclose(v,numeric,atol=1e-7)
 a,b=m.previous.coefficients(r);variance=.36*a*a+b*b;mean=2.2*a
 direct=np.array([(mean*np.tanh(mean*x/variance+.5*np.log(.7/.3))-x)/variance,-y/variance])
 assert np.allclose(v,direct,atol=1e-12)
 checkpoint.append(dict(r=r,position=probe.tolist(),score=v.tolist(),magnitude=float(np.linalg.norm(v))))
assert np.allclose(m.s_at(probe,1),-probe)
assert m.s_at(probe,0)[0]>0 and m.s_at(probe,1)[0]<0
assert np.linalg.norm(m.s_at(probe,.75))<np.linalg.norm(m.s_at(probe,0))
assert np.linalg.norm(m.s_at(probe,.75))<np.linalg.norm(m.s_at(probe,1))
assert np.array_equal(probe,m.PROBE)
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE.parent/'chapter_00/scene.py',HERE.parent/'chapter_02/scene.py',HERE.parent/'chapter_04/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=60,frames=1800,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,time_dependent_score='passed',fixed_probe_checkpoints=checkpoint,standard_normal_endpoint='passed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 60s, 1800 frames, 1080p30, 9 captions, full decode; gradient error',error)
