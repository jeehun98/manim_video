from pathlib import Path
import json,subprocess,numpy as np
P=Path(__file__).resolve().parent;R=P.parents[2];r=json.loads((P/'verification.json').read_text(encoding='utf8'));final=Path(r['output']);rows=[]
def chunk(path,start):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ss',f'{start:.9f}','-t','4','-map','0:a:0','-ac','1','-ar','48000','-f','f32le','-']),dtype='<f4').copy()
for c in r['chapters']:
 src=chunk(c['audio'],0);dst=chunk(final,c['start_seconds']);n=min(len(src),len(dst));src=src[:n];dst=dst[:n];assert n>=191000
 corr=float(np.corrcoef(src,dst)[0,1]);assert corr>.97,(c['number'],corr)
 rows.append(dict(chapter=c['number'],source_offset=0,final_offset=c['start_seconds'],correlation=corr))
r['audio_alignment_check']=rows;(P/'verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(rows,ensure_ascii=False,indent=2))
