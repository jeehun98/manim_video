"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_10_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==2280
assert abs(float(probe['format']['duration'])-76)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_10/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==11
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[4,10,16,26,29,38,47,52,59,69,76]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
report=m.REPORT
assert report['updates']==10000 and report['batch']==512
assert report['architecture']==[3,64,64,64,2]
assert report['validation_noise_mse']<.5
assert report['generation_inputs']=='fresh N(0,I) and frozen learned network only'
initial=m.GEN['initial'];generated=m.GEN['generated'];original=m.GEN['original']
assert initial.shape==generated.shape==(6000,2) and original.shape==(24000,2)
assert np.max(np.abs(initial.mean(0)))<.05 and np.max(np.abs(initial.var(0)-1))<.06
assert np.array_equal(initial[:320],m.GEN['trajectory'][0])
assert np.array_equal(generated[:320],m.GEN['trajectory'][-1])
for key in ['generated','second']:
 x=m.GEN[key];assert abs(np.mean(x[:,0]<0)-.3)<.04
 for side,center in [(x[:,0]<0,-2.2),(x[:,0]>=0,2.2)]:
  assert abs(x[side,0].mean()-center)<.2
  assert np.all((x[side].std(0)>.5)&(x[side].std(0)<.7))
# Independent NumPy inference must reproduce saved Torch predictions.
error=float(np.max(np.abs(m.predict_noise(m.GEN['checkx'],m.GEN['checkr'])-m.GEN['checkprediction'])))
assert error<1e-5,error
# Replay the actual ODE from fresh noise with only frozen weights, no density/original lookup.
x=initial[:32].astype(float).copy();h=(5-.005)/500
for i in range(500):
 t=5-i*h;v=m.velocity(x,t);mid=x+.5*h*v;x+=h*m.velocity(mid,t-.5*h)
replay_error=float(np.max(np.abs(x-generated[:32])))
assert replay_error<.003,replay_error
assert np.all(np.isfinite(m.GEN['trajectory']))
assert m.GEN['times'][0]==5 and m.GEN['times'][-1]==.005
assert abs(report['source']['left']-np.mean(original[:,0]<0))<1e-12
assert abs(report['generated']['left']-np.mean(generated[:,0]<0))<1e-12
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',HERE/'train_generate.py',HERE/'noise_predictor.pt',HERE/'weights.npz',HERE/'generation.npz',HERE/'training_report.json',*[HERE.parent/f'chapter_{i:02}/scene.py' for i in [0,2,4,6,7,8,9]],HERE.parent/'chapter_09/simulation.py',HERE.parent/'chapter_09/simulation.npz',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=76,frames=2280,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,training=report,numpy_vs_torch_prediction_max_abs_error=error,independent_ode_replay_max_abs_error=replay_error,memorization_claim='not inferred from independent random seeds',sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 76s, 2280 frames, 1080p30, 11 captions, full decode; network inference error',error)
