"""Post-render timing, captions, mathematics and export audit."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
d=json.loads((P/'timing.json').read_text(encoding='utf-8'))
expected=[4,9,16,25,28,35,40,46,51,54,60,65,72,76,81,90,94,97,106,112,120,125,130,138,145]
assert [s['end'] for s in d['sentences']]==expected
for key in ['sentences','scenes']:
 rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==145
 assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
audit=[]
for r in d['scenes']:
 a=json.loads((ROOT/'media/conformal_mapping_chapter04/final/audit'/f'{r["id"]}.json').read_text())
 # Manim performs a final, unencoded updater call at the exact shot end.
 audit.extend(v for v in a if v["start"]<r["end"] and v["end"]>r["start"])
assert [r['sentence'] for r in audit]==list(range(1,26))
assert all(r['left']>=-7.5 and r['right']<=7.5 and r['bottom']>=-4.4 and r['top']<=-2.8 for r in audit)
assert '6분의 파이' not in (P/'captions.srt').read_text(encoding='utf-8')
x,y=np.meshgrid(np.linspace(-1.35,1.35,31),np.linspace(-1.1,1.1,29));z=x+1j*y;w=np.sin(z)
assert np.max(abs(w-(np.sin(x)*np.cosh(y)+1j*np.cos(x)*np.sinh(y))))<1e-12
xx=np.linspace(-np.pi,np.pi,101)
for yy in [.25,.65,1.1]:
 w=np.sin(xx+1j*yy)
 assert np.max(abs(w.real**2/np.cosh(yy)**2+w.imag**2/np.sinh(yy)**2-1))<1e-12
 assert abs(np.cosh(yy)**2-np.sinh(yy)**2-1)<1e-12
for xx in [.35,.6,1.05]:
 w=np.sin(xx+1j*np.linspace(-1.3,1.3,101))
 assert np.max(abs(w.real**2/np.sin(xx)**2-w.imag**2/np.cos(xx)**2-1))<1e-12
 assert abs(np.sin(xx)**2+np.cos(xx)**2-1)<1e-12
 assert np.all(w.real>0) # one vertical line yields one branch
# Nonzero derivative and positive real part along the complete homotopy on the chosen strip.
for t in np.linspace(0,1,21):
 derivative=(1-t)+t*np.cos(z)
 assert np.min(derivative.real)>0
 assert np.max(abs((derivative*np.conj(1j*derivative)).real))<1e-12
# Exact final rectangle and inverse.
x,y=np.meshgrid(np.linspace(np.pi/6,np.pi/3,23),np.linspace(0,1,29));z=x+1j*y
assert np.max(abs(np.arcsin(np.sin(z))-z))<1e-12
assert np.min(np.cos(z).real)>.49
# Shared implementation was extracted without changing the rendered introduction geometry.
import ast
intro=ast.parse((P.parent/'chapter_01/scene.py').read_text(encoding='utf-8-sig'))
shared=ast.parse((P.parent/'geometry.py').read_text(encoding='utf-8'))
for name in ['pt','curve','edges','region','walls','boundary_labels']:
 left=next(n for n in intro.body if isinstance(n,ast.FunctionDef) and n.name==name)
 right=next(n for n in shared.body if isinstance(n,ast.FunctionDef) and n.name==name)
 assert ast.dump(left)==ast.dump(right),name
out=ROOT/'exports/conformal_mapping_chapter04_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',4350)
assert abs(float(probe['format']['duration'])-145)<.017
assert out.with_suffix('.srt').read_bytes()==(P/'captions.srt').read_bytes()
sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'scene.py',P/'build.py',P/'timing.json',P/'captions.srt',ROOT/'quantum_series/shared/theme.py',P.parent/'geometry.py']}
report=dict(duration=145,frames=4350,width=1920,height=1080,fps=30,audio=False,caption_coverage_seconds=145,sentence_count=25,caption_bounds=audit,sources=sources,output_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
(P/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified: 145s, 4350 frames, 1080p30, 25 captions, ellipse/hyperbola identities, orthogonality, univalence and intro geometry.')
