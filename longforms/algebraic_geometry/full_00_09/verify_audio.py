from pathlib import Path
import json,subprocess,numpy as np
HERE=Path(__file__).resolve().parent
report=json.loads((HERE/'verification.json').read_text(encoding='utf-8'))
final=Path(report['output']);rows=[]
def chunk(path,start):
 data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ss',f'{start:.9f}','-t','4','-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-'])
 return np.frombuffer(data,dtype='<f4').copy()
for c in report['chapters']:
 for local in [0,c['source_audio_duration']/2,max(0,c['source_audio_duration']-5)]:
  src=chunk(c['audio'],local);dst=chunk(final,c['start_seconds']+local);paired=chunk(c['output'],local)
  n=min(len(src),len(dst),len(paired));assert n>180000
  src,dst,paired=src[:n],dst[:n],paired[:n]
  corr=float(np.corrcoef(src,dst)[0,1]);pair_corr=float(np.corrcoef(src,paired)[0,1])
  assert corr>.97 and pair_corr>.97,(c['number'],local,corr,pair_corr)
  rows.append(dict(chapter=c['number'],source_offset=local,final_offset=c['start_seconds']+local,final_correlation=corr,paired_correlation=pair_corr))
report['audio_alignment_check']=rows
report['audio_alignment_method']='Decoded original versus paired and final 48k PCM; beginning, middle and end of all ten tracks; 30 samples of 4 seconds each; correlation > 0.97'
(HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'PASS: {len(rows)} audio comparisons; minimum final correlation {min(r["final_correlation"] for r in rows):.6f}; minimum paired correlation {min(r["paired_correlation"] for r in rows):.6f}')
