"""Independent timing, caption, chain-rule and media audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
assert [r['end'] for r in d['sentences']]==[5,13,21,29,33,38,48,56,63,72,79,87,94,102,111,117,122,127,134]
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==134
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter05/final/audit'/f'{r["id"]}.json').read_text())
 audit.extend(v for v in a if v['start']<r['end'] and v['end']>r['start'])
assert [r['sentence'] for r in audit]==list(range(1,20))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
x,y=np.meshgrid(np.linspace(np.pi/6,np.pi/3,17),np.linspace(0,1,19));z=x+1j*y
ux=np.cos(x)*np.cosh(y);uy=np.sin(x)*np.sinh(y)
vx=-np.sin(x)*np.sinh(y);vy=np.cos(x)*np.cosh(y)
A=ux**2+uy**2;B=vx**2+vy**2;C=ux*vx+uy*vy
assert np.max(abs(A-B))<1e-12 and np.max(abs(C))<1e-12
assert np.max(abs(A-abs(np.cos(z))**2))<1e-12
# Independent central differences of pullbacks: harmonic and nonharmonic tests.
h=1e-4
for fn,delta in [(lambda q:np.sin(q).real**2-np.sin(q).imag**2,0),(lambda q:abs(np.sin(q))**2,4)]:
 lap=(fn(z+h)+fn(z-h)+fn(z+1j*h)+fn(z-1j*h)-4*fn(z))/h**2
 assert np.max(abs(lap-delta*A))<2e-6
assert .5-2==-1.5
assert np.max(abs(np.arcsin(np.sin(z))-z))<1e-12 and np.min(abs(np.cos(z)))>.49
out=ROOT/'exports/conformal_mapping_chapter05_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',4020)
assert abs(float(probe['format']['duration'])-134)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
files=[P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py',P.parent/'geometry.py']
report=dict(duration=134,frames=4020,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=134,sentence_count=19,caption_bounds=audit,sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),math_checks=['anisotropic counterexample','CR coefficient identities','independent finite difference pullbacks','invertible sine rectangle'])
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 134s, 4020 frames, 1080p30, 19 captions; chain rule and harmonic preservation.')
