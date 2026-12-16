"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_01_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2130
assert abs(float(probe['format']['duration'])-71)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_01/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==10
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[7,17,26,32,40,47,50,59,67,71]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
assert np.array_equal(m.SAMPLES[:500],m.shared.SAMPLES)
assert abs(np.linalg.norm(m.gradient(*m.A))-.3007)<.001
assert np.linalg.norm(m.gradient(*m.B))<.001
for n,dx in [(600,.5),(4000,.35),(24000,.25)]:
 counts,_,_=np.histogram2d(m.SAMPLES[:n,0],m.SAMPLES[:n,1],bins=(np.arange(-5,5+dx*.1,dx),np.arange(-2.5,2.5+dx*.1,dx)))
 assert .999<=counts.sum()/n<=1

subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE.parent/'chapter_00/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=71,frames=2130,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 71s, 2130 frames, 1080p30, 10 captions, full decode; gradient error',error)
