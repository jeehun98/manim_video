"""Post-render timing, captions, mathematics and export audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
expected=[5,11,19,24,28,33,37,40,47,55,61,66,70,79,85,91,97,106,111,116,123,129,135,142]
assert [s['end'] for s in d['sentences']]==expected
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==142
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter03/final/audit'/f'{r["id"]}.json').read_text())
 # Manim performs a final, unencoded updater call at the exact shot end.
 audit.extend(v for v in a if v["start"]<r["end"] and v["end"]>r["start"])
assert [r['sentence'] for r in audit]==list(range(1,25))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
assert '2분의 1' not in (P/'captions.srt').read_text(encoding='utf-8')
y=np.linspace(-200,200,401);w=1/(1+1j*y)
assert np.max(np.abs((w.real-.5)**2+w.imag**2-.25))<1e-12
assert np.all(np.abs(w)>0)
cayley=lambda z:(z-1j)/(z+1j)
inv=lambda w:1j*(1+w)/(1-w)
x,y=np.meshgrid(np.linspace(-4,4,23),np.linspace(.03,5,21));z=x+1j*y;w=cayley(z)
assert np.all(abs(w)<1)
assert np.max(abs(inv(w)-z))<1e-12
real=np.linspace(-100,100,101);boundary=cayley(real)
assert np.max(abs(abs(boundary)-1))<1e-12
assert np.all(abs(boundary-1)>0)
assert np.max(abs((1-2j/(z+1j))-w))<1e-12
assert np.max(abs(abs(w)-abs(z-1j)/abs(z+1j)))<1e-12
# Every finite upper-half-plane point has nonzero conformal derivative.
dc=2j/(z+1j)**2
assert np.all(abs(dc)>0)
assert np.max(abs((dc*np.conj(1j*dc)).real))<1e-12
# General c!=0 decomposition and nondegenerate example.
a,b,c,d=1+.3j,.2-.7j,.7+.1j,1-.4j
assert abs(a*d-b*c)>0
assert np.max(abs((a*z+b)/(c*z+d)-(a/c+(b*c-a*d)/c**2/(z+d/c))))<1e-12
out=ROOT/'exports/conformal_mapping_chapter03_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',4260)
assert abs(float(probe['format']['duration'])-142)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py']}
report=dict(duration=142,frames=4260,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=142,sentence_count=24,caption_bounds=audit,sources=sources,output_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 142s, 4260 frames, 1080p30, 24 captions, reciprocal circle, decomposition, distance ratio and inverse.')
