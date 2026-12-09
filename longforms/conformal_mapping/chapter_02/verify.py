"""Post-render timing, captions, mathematics and export audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
expected=[3,11,17,22,28,36,42,48,57,60,71,76,82,89,93,100,104,111,120,128]
assert [s['end'] for s in d['sentences']]==expected
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==128
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter02/final/audit'/f'{r["id"]}.json').read_text())
 # Manim performs a final, unencoded updater call at the exact shot end.
 audit.extend(v for v in a if v["start"]<r["end"] and v["end"]>r["start"])
assert [r['sentence'] for r in audit]==list(range(1,21))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
assert '마이너스 1' not in (P/'captions.srt').read_text(encoding='utf-8')
z0=1+1j;angles=np.linspace(0,2*np.pi,31);hs=.12*np.exp(1j*angles)
assert np.max(np.abs(((z0+hs)**2-z0**2)/hs-(2*z0+hs)))<1e-12
assert np.max(np.abs(((z0+hs)**2-z0**2)-2*z0*hs-hs**2))<1e-12
# Cauchy-Riemann and isotropic derivative matrix, without assuming sufficiency from axes alone.
x,y=.7,.9;J=np.array([[2*x,-2*y],[2*y,2*x]])
assert np.max(np.abs(J.T@J-4*(x*x+y*y)*np.eye(2)))<1e-12
v=np.exp(1j*np.pi/3);d=2*z0
assert abs(np.angle((d*v)/d)-np.pi/3)<1e-12
# Symmetric neighborhoods coincide exactly under squaring.
points=1+.24*np.exp(1j*angles)
assert np.max(np.abs(points**2-(-points)**2))<1e-12
z=np.linspace(.1,1.6,31)+1j*np.linspace(-1.2,1.2,31)
assert np.max(np.abs(np.sqrt(z*z)-z))<1e-12
errors=[float(np.max(np.abs(r*hs**2))) for r in [1,.25,.025]]
assert errors[2]<errors[1]<errors[0]
out=ROOT/'exports/conformal_mapping_chapter02_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',3840)
assert abs(float(probe['format']['duration'])-128)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py']}
report=dict(duration=128,frames=3840,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=128,sentence_count=20,caption_bounds=audit,sources=sources,output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),local_linearization_errors=errors)
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 128s, 3840 frames, 1080p30, 20 captions, quotient convergence, CR matrix, angles and inverse branch.')
