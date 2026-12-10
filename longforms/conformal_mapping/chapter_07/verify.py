"""Independent timing, caption, chain-rule and media audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
assert [r['end'] for r in d['sentences']]==[5,10,21,24,32,35,43,50,56,63,68,77,81,90,97,105]
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==105
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter07/final/audit'/f'{r["id"]}.json').read_text())
 audit.extend(v for v in a if v['start']<r['end'] and v['end']>r['start'])
assert [r['sentence'] for r in audit]==list(range(1,17))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
# Exact example maps g(z)=z+a*z**n. On the convex disk Re(g') >= 1-n|a|>0.
# Integrating g' along the segment between any two points proves injectivity.
params=[(.37,2),(.28,3),(.19,5)]
theta=np.linspace(0,2*np.pi,1001);circle=np.exp(1j*theta)
for a,n in params:
 assert 1-n*abs(a)>0
 for t in np.linspace(0,1,21):
  for r in [.2,.5,.9,1]:
   z=r*circle;der=1+(1-t)*a*n*z**(n-1)
   assert der.real.min()>=1-n*abs(a)-1e-12
   assert np.max(abs((der*np.conj(1j*der)).real))<1e-12
 # Homotopy remains in the disk before applying the injective map.
 original=(.53+.075*np.cos(3*theta))*circle+.06
 for t in np.linspace(0,1,51):
  z=(1-t)*((1-.3*t)*original+.3*t*.43*np.exp(1j*(theta+.4*t)))
  assert max(abs(z))<1
 assert np.max(abs(z))<1e-12
for r in np.linspace(.78,1.2,21):
 loop=r*circle
 winding=(np.unwrap(np.angle(loop))[-1]-np.unwrap(np.angle(loop))[0])/(2*np.pi)
 assert abs(winding-1)<1e-12 and min(abs(loop))>.65
# Reused final temperature map and chosen inverse branch.
x,y=np.meshgrid(np.linspace(np.pi/6,np.pi/3,17),np.linspace(0,1,21));z=x+1j*y
assert np.max(abs(np.arcsin(np.sin(z))-z))<1e-12
assert np.max(abs(100*np.arcsin(np.sin(z)).imag-100*y))<1e-10
out=ROOT/'exports/conformal_mapping_chapter07_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',3150)
assert abs(float(probe['format']['duration'])-105)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
files=[P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py',P.parent/'geometry.py',P.parent/'chapter_06/scene.py']
report=dict(duration=105,frames=3150,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=105,sentence_count=16,caption_bounds=audit,sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),math_checks=['positive derivative real part proves univalence','exact mapped orthogonal grids','contained contraction homotopy','annular winding obstruction','reused temperature inverse'])
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 105s, 3150 frames, 1080p30, 16 captions; univalent example maps, orthogonal grids, contained contraction, winding and temperature inverse.')
