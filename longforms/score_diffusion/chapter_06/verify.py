"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_06_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2070
assert abs(float(probe['format']['duration'])-69)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_06/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==10
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[5,11,19,26,34,42,50,53,65,69]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
# Distinguish the standard-normal target from its scaled displacement.
assert np.allclose(m.A*m.A+m.B*m.B,1)
assert np.allclose(m.OBSERVATION,[1,1])
assert np.allclose(m.OBSERVATION-m.A*m.ORIGINAL,m.B*m.EPSILON)
assert not np.allclose(m.EPSILON,m.B*m.EPSILON)
assert np.allclose(m.PREDICTION-m.EPSILON,[.6,-.3])
assert abs(m.SQUARED_ERROR-.45)<1e-12
for x,r,e,y in zip(m.BATCH_X,m.BATCH_R,m.BATCH_E,m.BATCH_Y):
 assert np.allclose(np.sqrt(1-r)*x+np.sqrt(r)*e,y)
assert np.allclose(m.AMBIGUOUS_Y,np.zeros((2,2)))
assert not np.array_equal(m.AMBIGUOUS_X[0],m.AMBIGUOUS_X[1])
assert not np.array_equal(m.AMBIGUOUS_E[0],m.AMBIGUOUS_E[1])
assert np.allclose(m.AMBIGUOUS_Y[0],m.AMBIGUOUS_Y[1],atol=1e-14)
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
result=dict(duration=69,frames=2070,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,training_pairs='passed',scaled_noise_distinction='passed',squared_error=m.SQUARED_ERROR,ambiguous_observation='passed',network_visualization='conceptual - no trained network claimed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 69s, 2070 frames, 1080p30, 10 captions, full decode; gradient error',error)
