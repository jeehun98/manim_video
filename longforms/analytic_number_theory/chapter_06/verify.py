from pathlib import Path
import json,hashlib,subprocess
p=Path(__file__).resolve().parent;root=p.parents[2];data=json.loads((p/'timing.json').read_text(encoding='utf8'))
video=root/'exports/analytic_number_theory_06_long.mp4'
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=meta['streams'];assert v['codec_type']=='video';assert (v['width'],v['height'])==(1920,1080);assert v['avg_frame_rate']=='60/1';assert int(v['nb_frames'])==12300;assert float(meta['format']['duration'])==205
records=[]
for sc in data['scenes']:
 rows=json.loads((root/f"media/analytic_number_theory_06/final/audit/{sc['id']}.json").read_text());records+=rows
 for row in rows:
  sent=data['sentences'][row['sentence']-1]
  assert abs(row['at']-max(sc['start'],sent['start']))<=1/60+.001,(sc,row)
  assert row['left']>=-7.3 and row['right']<=7.3
  assert row['bottom']>=-4.2 and row['top']<=-3.0
assert set(r['sentence'] for r in records)==set(range(1,34))
assert data['sentences'][-1]['end']==205
for a,b in zip(data['sentences'],data['sentences'][1:]):assert a['end']==b['start']
assert (root/'exports/analytic_number_theory_06_long.srt').read_bytes()==(p/'captions.srt').read_bytes()
report=dict(video=str(video),duration=205,resolution=[1920,1080],fps=60,frames=12300,scene_count=22,caption_count=33,audio='silent; no TTS supplied',caption_timing='All approved starts and ends preserved, rendered onset within one frame',caption_bounds='All within x ±7.3, y -4.2 to -3.0',decode='Passed in build.py',visual_review='Twenty-two scene end states; representative animation 05/06/12/19/22; final keyframes inspected',sources={f:hashlib.sha256((p/f).read_bytes()).hexdigest() for f in ['scene.py','build.py','timing.json','math_validation.json','math_values.npz']})
(p/'render_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:report[k] for k in ['duration','resolution','fps','frames','scene_count','caption_count','audio']},ensure_ascii=False))
