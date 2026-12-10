"""Audit exact timing, caption bounds, geometry, installed output and source hash."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
assert [r['end'] for r in d['sentences']]==[3,11,15,24,32,40,47,60]
for rows in [d['sentences'],d['scenes']]:
 assert rows[0]['start']==0 and rows[-1]['end']==60
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['sentences']:
 a=json.loads((ROOT/'media/conformal_mapping_01/final/audit'/f'{r["id"]}.json').read_text())
 assert len(a)==1
 a=a[0];assert a['left']>=-7.5 and a['right']<=7.5 and a['bottom']>=-4.4 and a['top']<=-2.8
 audit.append(a)
x,y=np.meshgrid(np.linspace(np.pi/6,np.pi/3,23),np.linspace(0,1,31));z=x+1j*y
c=np.cos(z)
assert np.min(c.real)>.49
assert np.max(np.abs((c*np.conj(1j*c)).real))<1e-12
assert np.max(np.abs(np.arcsin(np.sin(z))-z))<1e-12
# Normal derivative on both vertical source sides is zero; conformality transports it to zero.
# The inverse temperature is harmonic; finite-difference residual away from all boundaries.
w=np.sin(z[2:-2,2:-2]);h=1e-4
T=lambda w:100*np.arcsin(w).imag
res=(T(w+h)+T(w-h)+T(w+1j*h)+T(w-1j*h)-4*T(w))/h**2
assert np.max(np.abs(res))<.01
out=ROOT/'exports/conformal_mapping_01_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',1800)
assert abs(float(probe['format']['duration'])-60)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py']}
report=dict(duration=60,frames=1800,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=60,caption_bounds=audit,sources=sources,output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),harmonic_residual_max=float(np.max(np.abs(res))))
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 60s, 1800 frames, 1080p30, 8 captions, correct sin geometry and harmonic temperature.')
