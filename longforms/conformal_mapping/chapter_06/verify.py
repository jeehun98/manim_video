"""Independent timing, caption, chain-rule and media audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
assert [r['end'] for r in d['sentences']]==[8,14,22,26,31,34,40,46,55,60,67,74,83,88,95,103,107,114,119,128]
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==128
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter06/final/audit'/f'{r["id"]}.json').read_text())
 audit.extend(v for v in a if v['start']<r['end'] and v['end']>r['start'])
assert [r['sentence'] for r in audit]==list(range(1,21))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
# Verify transported temperature, PDE, gradient, insulation, and numerical example.
x,y=np.meshgrid(np.linspace(np.pi/6,np.pi/3,19),np.linspace(0,1,23));z=x+1j*y;w=np.sin(z)
def temp(w):return 100*np.arcsin(w).imag
assert np.max(abs(temp(w)-100*y))<1e-10
h=1e-4
lap=(temp(w+h)+temp(w-h)+temp(w+1j*h)+temp(w-1j*h)-4*temp(w))/h**2
assert np.max(abs(lap))<.001
q=-100j/np.conj(np.cos(z))
qx=-(temp(w+h)-temp(w-h))/(2*h);qy=-(temp(w+1j*h)-temp(w-1j*h))/(2*h)
assert np.max(abs(q-(qx+1j*qy)))<.001
assert np.max(abs(abs(q)-100/abs(np.cos(z))))<1e-10
for xx in [np.pi/6,np.pi/3]:
 zz=xx+1j*np.linspace(0,1,31);d=np.cos(zz);normal=d/abs(d);flux=-100j/np.conj(d)
 assert np.max(abs((flux*np.conj(normal)).real))<1e-10
assert np.max(abs(temp(np.sin(x[:,0]+0j))))<1e-10
assert np.max(abs(temp(np.sin(x[:,0]+1j))-100))<1e-10
zz=np.arcsin(.9+.4j)
assert np.pi/6<zz.real<np.pi/3 and 0<zz.imag<1
assert abs(100*zz.imag-58.6502)<.0001
assert 100/abs(np.cos(np.pi/4+.2j))>100/abs(np.cos(np.pi/4+.8j))
out=ROOT/'exports/conformal_mapping_chapter06_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',3840)
assert abs(float(probe['format']['duration'])-128)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
files=[P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py',P.parent/'geometry.py']
report=dict(duration=128,frames=3840,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=128,sentence_count=20,caption_bounds=audit,sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),math_checks=['transported temperature','finite difference PDE and gradient','insulating normal flux','inverse temperature example','variable flux magnitude'])
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 128s, 3840 frames, 1080p30, 20 captions; temperature, Laplace equation, gradient, insulation and inverse example.')
