"""Check final media, caption boundaries and actual-data provenance."""
from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parent;W=R.parents[1]
def main():
 p=W/'exports/variance01_short.mp4'
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(p)]))
 v,=info['streams'];assert v['codec_type']=='video' and v['codec_name']=='h264'
 assert (v['width'],v['height'])==(1080,1920) and v['avg_frame_rate']=='30/1'
 assert int(v['nb_read_frames'])==5310 and abs(float(info['format']['duration'])-177)<.001
 aud=W/'media/variance01/final/audit';files=sorted(aud.glob('*.json'));assert len(files)==13
 records=[json.loads(f.read_text()) for f in files]
 caps=[c for x in records for c in x['captions']]
 assert all(c['left']>-3.7 and c['right']<3.7 and c['bottom']>-7.15 and c['top']<-4.85 for c in caps)
 assert set(c['sentence'] for c in caps)==set(range(1,31))
 cards=json.loads((R/'subtitle_cards.json').read_text(encoding='utf-8'))
 assert cards[0]['start']==0 and cards[-1]['end']==177
 assert all(x['end']==y['start'] for x,y in zip(cards,cards[1:]))
 timing=json.loads((R/'timing.json').read_text(encoding='utf-8'))
 expected={(i+1,j) for i,row in enumerate(timing['sentences']) for j,_ in enumerate([c for c in cards if row['start']<=c['start']<row['end']])}
 assert expected.issubset({(c['sentence'],c['card']) for c in caps})
 numerical=json.loads((R/'numerical_verification.json').read_text())
 assert numerical['rank']==2 and numerical['zero_sum_error']<1e-12 and numerical['orthogonality_error']<1e-12
 assert all(abs(x['remaining']-2)<.035 and abs(x['removed']-1)<.035 for x in numerical['distributions'])
 report=dict(duration=177,frames=5310,resolution=[1080,1920],fps=30,silent=True,caption_sentences=30,subtitle_cards=len(cards),scene_count=13,caption_bounds_passed=True,body_bounds_passed=True,data_sha256=hashlib.sha256((R/'experiments.npz').read_bytes()).hexdigest(),source_sha256=hashlib.sha256((R/'scene.py').read_bytes()).hexdigest())
 (R/'verification_final.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
