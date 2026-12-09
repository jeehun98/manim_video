"""Post-render timing, captions, mathematics and export audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
expected=[4,11,15,19,22,26,30,33,36,39,48,54,58,66,73,78,86,90,93,98]
assert [s['end'] for s in d['sentences']]==expected
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==98
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter01/final/audit'/f'{r["id"]}.json').read_text())
 # Manim performs a final, unencoded updater call at the exact shot end.
 audit.extend(v for v in a if v["start"]<r["end"] and v["end"]>r["start"])
assert [r['sentence'] for r in audit]==list(range(1,21))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
assert '두 배' not in (P/'captions.srt').read_text(encoding='utf-8')
assert '45도' not in (P/'captions.srt').read_text(encoding='utf-8')
assert abs(np.degrees(np.arctan(.5))-26.565051177)<1e-9
F=lambda z:np.expm1(.4*z)/.4
z0=.5+.7j;hs=np.linspace(-.9,.9,101)*(1+1j);errors=[]
for e in [1,.25,.025]:errors.append(float(np.max(np.abs((F(z0+e*hs)-F(z0))/e-np.exp(.4*z0)*hs))))
assert errors[2]<errors[1]<errors[0]
z=np.linspace(-1.2,1.2,31)+1j*np.linspace(-1.2,1.2,31);dp=np.exp(.4*z)
assert np.max(np.abs((dp*np.conj(1j*dp)).real))<1e-12
out=ROOT/'exports/conformal_mapping_chapter01_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',2940)
assert abs(float(probe['format']['duration'])-98)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py']}
report=dict(duration=98,frames=2940,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=98,sentence_count=20,caption_bounds=audit,sources=sources,output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),local_linearization_errors=errors)
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 98s, 2940 frames, 1080p30, 20 captions, angle change and local convergence.')
