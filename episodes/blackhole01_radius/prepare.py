import json,sys,subprocess
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from episodes.complex_flow02.prepare import ms,stamp,font,wrap
work=root/'media/blackhole01'
work.mkdir(exist_ok=True,parents=True)
src=root/'exports/블랙홀_탈출속도.mp3'
frames=5385
def prepare():
 audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','16000','-f','f32le','-']),'<f4')
 assert abs(len(audio)/16000-frames/30)<.01
 splits=['크기만','','','','더 이상|지구에서','','에너지','발사한','지표면에서는','속력도','중력 위치','물체의','중력 상수|지구의 질량을','탈출에','','탈출 속도는','이제는','빛의 속도|어떤 반지름이','2GM을','','','회전하지|사건의|놀랍게도','','빛을','약 8.9','공보다','','','8.9밀리미터에|약 3킬로미터가','','빛의 속도의|콤팩트니스라는','슈바르츠실트|현재 천체의','콤팩트니스는','질량이|각각의|콤팩트니스는']
 rows=[];caps=[]
 for i,block in enumerate(src.with_suffix('.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')):
  idx,span,msg=block.strip().splitlines()
  s,e=map(ms,span.split(' --> '))
  assert int(idx)==i+1 and s<e and (not rows or s>=rows[-1]['end_ms'])
  rows.append(dict(id=i+1,start_ms=s,end_ms=e,text=msg))
  pos=[0]+[msg.index(word) for word in splits[i].split('|') if word]+[len(msg)]
  def split(j):
   goal=round(s+(e-s)*j/len(msg))
   return min(range(goal-280,goal+281,10),key=lambda t:abs(t-goal)/420+min(1,abs(audio[t*16-260:t*16+260]).mean()*100))
  times=[s]+list(map(split,pos[1:-1]))+[e]
  for l,r,t,u in zip(pos,pos[1:],times,times[1:]):
   v=wrap(msg[l:r].strip())
   for a,b in [('지표면에서는 이','지표면에서는'),('양변에 반지름 R을 곱한','양변에 반지름 R을 곱한 뒤'),('빛을 바깥쪽으로 보내도 먼','빛을 바깥쪽으로 보내도')]:
    if v.startswith(a):v=b+'\n'+v.replace('\n',' ')[len(b):].strip()
   if max(map(font.getlength,v.splitlines()))>852 or u-t<1020:print(i+1,t,u,v)
   caps.append([t,u,v])
 assert len(rows)==34 and e==177500
 (here/'timing.json').write_text(json.dumps(dict(fps=30,frames=frames,sentences=rows,captions_ms=caps),ensure_ascii=False,indent=2),encoding='utf8')
 (here/'captions.srt').write_text('\n\n'.join(f'{j+1}\n{stamp(t)} --> {stamp(u)}\n{v}' for j,(t,u,v) in enumerate(caps))+'\n',encoding='utf8')
 return caps
if __name__=='__main__':prepare()
