"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_09_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==3300
assert abs(float(probe['format']['duration'])-110)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_09/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==16
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[5,14,18,28,32,41,48,56,58,67,76,86,90,98,104,110]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
import math
report=m.REPORT
assert report['initial']=='exact p_T Gaussian mixture'
assert report['n']==12000 and report['steps']==1000 and report['h']==.005
assert np.array_equal(m.SIM['sde'][0],m.SIM['ode'][0])
for key in ['sde','ode']:
 x=m.SIM[key+'_final'];var=x.var(axis=0)
 assert abs(np.mean(x[:,0]<0)-.3)<.02
 assert abs(var[1]-.36)<.025 and abs(var[0]-4.4256)<.16
 assert abs(x[:,0].mean()-.88)<.08
 assert not np.array_equal(m.SIM[key][0],m.SIM[key][-1])
assert m.SIM['ascent_final'][:,1].var()<1e-8
for row in report['metrics']:
 a=np.exp(-row['t']);target_variance=[1+3.4256*a*a,1-.64*a*a]
 for method in ['sde','ode']:
  assert np.max(np.abs(np.array(row[method]['variance'])-target_variance))<.17
  assert abs(row[method]['mean'][0]-.88*a)<.09
# Gaussian-mixture score finite differences and Fokker-Planck / continuity identity.
def density(p,t):
 a=np.exp(-t);v=1-.64*a*a
 return sum(w*np.exp(-np.sum((p-np.array([c*a,0]))**2)/(2*v))/(2*np.pi*v) for w,c in [(.3,-2.2),(.7,2.2)])
error=0;continuity_error=0
for t in [.05,.3,1.5,4]:
 for p in np.random.default_rng(9).uniform([-3,-1],[3,1],(12,2)):
  h=1e-4;numeric=[];div=0
  for j in range(2):
   step=np.zeros(2);step[j]=h
   numeric.append((np.log(density(p+step,t))-np.log(density(p-step,t)))/(2*h))
   def flux(q):return density(q,t)*(-q-m.experiment.score(q,t))
   div+=(flux(p+step)[j]-flux(p-step)[j])/(2*h)
  error=max(error,float(np.max(np.abs(numeric-m.experiment.score(p,t)))))
  derivative=(density(p,t+h)-density(p,t-h))/(2*h)
  continuity_error=max(continuity_error,abs(derivative+div))
assert error<1e-6 and continuity_error<1e-6,(error,continuity_error)
# Standard-normal equilibrium: reverse probability-flow velocity is identically zero.
for p in [[1,2],[-3,.5]]:assert np.linalg.norm(np.array(p)+m.experiment.score(np.array(p),30))<1e-10
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE/'simulation.py',HERE/'simulation.npz',HERE/'simulation_report.json',HERE.parent/'chapter_08/scene.py',HERE.parent/'chapter_07/scene.py',HERE.parent/'chapter_06/scene.py',HERE.parent/'chapter_00/scene.py',HERE.parent/'chapter_02/scene.py',HERE.parent/'chapter_04/scene.py',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=110,frames=3300,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,simulation=report,continuity_max_abs_error=continuity_error,reverse_time_signs='passed',same_marginals_numerical_check='passed',network_visualization='analytic ideal - no trained network claimed',gradient_max_abs_error=error,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 110s, 3300 frames, 1080p30, 16 captions, full decode; gradient error',error)
