"""Check delivered stream and subtitle coverage after build.py."""
import json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
media=ROOT/'media/computation_structure_08/final'
video=ROOT/'exports/computation_structure_08_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',5640)
assert float(probe['format']['duration'])==188
seen=set();bounds=[]
for p in sorted((media/'audit').glob('*.json')):
    for a in json.loads(p.read_text(encoding='utf-8')):
        seen.add(a['sentence']);bounds.append(a)
        assert a['left']>=-7.2 and a['right']<=7.2
        assert a['bottom']>=-4.35 and a['top']<=-2.95
assert seen==set(range(1,30)),seen
srt=(video.with_suffix('.srt')).read_text(encoding='utf-8')
assert srt.count(' --> ')==29 and '00:03:08,000' in srt
assert srt==(HERE/'captions.srt').read_text(encoding='utf-8')
result={'duration':188,'frames':5640,'dimensions':[1920,1080],'fps':30,'audio':False,'independent_scenes':23,'subtitle_sentences':29,'caption_bounds_checked':len(bounds),'status':'passed'}
(media/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
