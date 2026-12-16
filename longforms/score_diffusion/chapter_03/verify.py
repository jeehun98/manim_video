"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_03_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2280
assert abs(float(probe['format']['duration'])-76)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_03/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==11
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[6,13,20,24,32,36,41,55,59,73,76]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
error=0
for x,y in np.random.default_rng(7).uniform([-4,-2],[4,2],(100,2)):
 h=1e-5
 numeric=np.array([(m.density(x+h,y)-m.density(x-h,y))/(2*h),(m.density(x,y+h)-m.density(x,y-h))/(2*h)])
 error=max(error,float(np.max(np.abs(numeric-m.gradient(x,y)))))
assert error<1e-7
# Verify actual dynamics and continuity with the previous chapter.
assert np.array_equal(m.INITIAL[:65],m.previous.RANDOM_PARTICLES)
assert np.sum(m.INITIAL[:,0]<0)==300 and len(m.INITIAL)==600 and len(m.TARGET)==600
assert m.ASCENT.shape==(251,600,2) and m.LANGEVIN.shape==(2001,600,2)
assert np.isfinite(m.LANGEVIN).all()
shown=m.LANGEVIN[:501]
assert np.max(np.abs(shown[:,:,0]*1.32))<7.4
assert np.min(shown[:,:,1]+.35)>-2.875 and np.max(shown[:,:,1]+.35)<3.6
for i in [0,20,100,249]:assert np.allclose(m.ASCENT[i+1],m.ascent_step(m.ASCENT[i]))
rng=np.random.default_rng(507)
for k in range(10):assert np.array_equal(m.LANGEVIN[k+1],m.langevin_step(m.LANGEVIN[k],rng))
assert np.std(m.ASCENT[-1,:,1])<.002
assert abs(np.std(m.LANGEVIN[100,:,1])-.6)<.08
assert abs(np.mean(m.LANGEVIN[500,:,0]<0)-.3)>.1
for points in [m.INITIAL[:20],m.LANGEVIN[250,:20]]:
 assert np.allclose(m.scores(points),np.array([m.score(*point) for point in points]))
(HERE/'simulation_audit.json').write_text(json.dumps(m.MOTION_AUDIT,ensure_ascii=False,indent=2),encoding='utf-8')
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
result=dict(duration=76,frames=2280,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,dynamics='passed',simulation=m.MOTION_AUDIT,gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 76s, 2280 frames, 1080p30, 11 captions, full decode; gradient error',error)
