"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_00_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==1590
assert abs(float(probe['format']['duration'])-53)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 a=json.loads((ROOT/'media/score_diffusion_00/final/audit'/f"{row['id']}.json").read_text())
 assert a['caption']==row['text'] and a['start']==row['start'] and a['end']==row['end']
 l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
 audit.append(a)
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=53,frames=1590,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 53s, 1590 frames, 1080p30, 8 captions, full decode; gradient error',error)
