"""Decode from zero and compare identical narration windows at exact chapter offsets."""
from pathlib import Path
import json,subprocess
import numpy as np

HERE=Path(__file__).resolve().parent
RATE=48000
def pcm(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ac','1','-ar',str(RATE),'-f','f32le','-']),dtype='<f4')

def main():
 report=json.loads((HERE/'verification.json').read_text(encoding='utf-8'))
 final=pcm(report['output']);checks=[]
 for chapter in report['chapters']:
  original=pcm(chapter['audio']);paired=pcm(chapter['output'])
  assert len(original)<=round(chapter['duration']*RATE),chapter['number']
  # End window stays within the original movie's final spoken sentence, away from padding.
  points=[1.,chapter['source_video_duration']/2,chapter['source_video_duration']-4]
  for local in points:
   a=round(local*RATE);b=round((chapter['start_seconds']+local)*RATE)
   src=original[a:a+RATE*2];pair=paired[a:a+RATE*2];dst=final[b:b+RATE*2]
   assert len(src)==len(pair)==len(dst)==RATE*2
   pair_corr=float(np.corrcoef(src,pair)[0,1]);final_corr=float(np.corrcoef(src,dst)[0,1])
   assert pair_corr>.98 and final_corr>.98,(chapter['number'],local,pair_corr,final_corr)
   checks.append(dict(chapter=chapter['number'],local_seconds=local,final_seconds=chapter['start_seconds']+local,paired_correlation=pair_corr,final_correlation=final_corr))
 result=dict(status='passed',rate=RATE,checks=checks,minimum_paired_correlation=min(c['paired_correlation'] for c in checks),minimum_final_correlation=min(c['final_correlation'] for c in checks))
 (HERE/'audio_alignment.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 report['audio_alignment_check']=result
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'All {len(checks)} narration windows match paired and final videos: min correlations {result["minimum_paired_correlation"]:.6f}, {result["minimum_final_correlation"]:.6f}')

if __name__=='__main__':main()
