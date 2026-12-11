"""Audit final artifact, exact caption boundaries and analytic gradient."""
import hashlib, json, subprocess, importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
video=ROOT/'exports/score_diffusion_11_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert v['codec_type']=='video' and (v['width'],v['height'])==(1920,1080)
assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==3150
assert abs(float(probe['format']['duration'])-105)<.017
rows=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['scenes']
audit=[]
for row in rows:
 group=json.loads((ROOT/'media/score_diffusion_11/final/audit'/f"{row['id']}.json").read_text(encoding='utf-8'))
 for a in group:
  l,r,b,t=a['bounds'];assert l>=-7.4 and r<=7.4 and b>=-4.35 and t<=-2.7
  audit.append(a)
expected=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))['sentences']
assert len(audit)==14
for actual,wanted in zip(audit,expected):
 assert all(actual[k]==wanted[k] for k in ['start','end','text'])
assert [a['end'] for a in audit]==[4,16,20,27,36,44,49,56,66,79,82,89,97,105]
assert audit[0]['start']==0 and all(a['end']==b['start'] for a,b in zip(audit,audit[1:]))
spec=importlib.util.spec_from_file_location('chapter',HERE/'scene.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.RGB.shape==(512,512,3) and m.DIMENSION==786432
flat=m.X0.reshape(-1)
assert len(flat)==786432 and np.array_equal(flat.reshape(512,512,3),m.X0)
assert np.array_equal(m.display_array(m.X0),m.RGB)
assert np.array_equal(m.SELECTED_RGB,[44,70,91])
assert np.allclose(m.RGB[0,0],flat[:3]*127.5+127.5)
assert 64*64*4==16384 and 786432/16384==48
assert abs(m.EPS.mean())<.005 and abs(m.EPS.std()-1)<.005
assert abs(m.Z.mean())<.005 and abs(m.Z.std()-1)<.005
error=0
for r in [0,.05,.2,.65,.8,1]:
 a=np.sqrt(1-r);b=np.sqrt(r);x=m.forward_array(r)
 assert np.allclose(x,a*m.X0+b*m.EPS)
 if b>0:
  recovered=(x-a*m.X0)/b
  error=max(error,float(np.max(np.abs(recovered-m.EPS))))
 assert m.display_array(x).dtype==np.uint8
assert error<3e-6,error
assert np.array_equal(m.forward_array(0),m.X0)
assert np.array_equal(m.forward_array(1),m.EPS)
assert np.max(m.forward_array(.8))>1 and np.min(m.forward_array(.8))<-1
assert np.array_equal(m.illustrative_picture(0),m.display_array(m.Z))
assert np.array_equal(m.illustrative_picture(1),m.RGB)
assert np.array_equal(m.GEN['trajectory'][-1],m.GEN['generated'][:320])
# Check that encoded caption regions contain visible text for every sentence.
caption_pixels=[]
for row in expected:
 t=(row['start']+row['end'])/2
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-vf','crop=1776:140:72:920,format=gray','-frames:v','1','-f','rawvideo','-'])
 bright=int(np.sum(np.frombuffer(raw,dtype=np.uint8)>150))
 assert bright>250,(row,bright)
 caption_pixels.append(bright)
subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],check=True)
files=[HERE/'scene.py',HERE/'timing.json',HERE/'build.py',*[HERE.parent/f'chapter_{i:02}/scene.py' for i in [0,2,4,6,7,8,9,10]],HERE.parent/'chapter_09/simulation.py',HERE.parent/'chapter_09/simulation.npz',HERE.parent/'chapter_10/generation.npz',HERE.parent/'chapter_10/weights.npz',HERE.parent/'chapter_10/training_report.json',ROOT/'quantum_series/shared/theme.py',video]
result=dict(duration=105,frames=3150,resolution=[1920,1080],fps=30,audio='none - no narration audio supplied',full_decode='passed',captions=audit,encoded_caption_bright_pixels=caption_pixels,rgb_shape=[512,512,3],dimension=786432,selected_rgb=m.SELECTED_RGB.tolist(),forward_noise_reconstruction_error=error,pixel_roundtrip='exact',image_generation_visual='explicit concept transition - not actual image-model generation',particle_visual='chapter 10 actual 2D learned generation; not a projection of image space',latent_shape_example=[64,64,4],latent_dimension=16384,sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
(HERE/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 105s, 3150 frames, 1080p30, 14 captions, full decode; noise reconstruction error',error)
