from pathlib import Path
import sys,json,subprocess
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from episodes.complex_flow02.prepare import wrap,font,ms,stamp
src=root/'exports/튜링_패턴.mp3'
def prepare():
 audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','16000','-f','f32le','-']),'<f4')
 splits=['그리고','점과 점','수학적으로','각 칸에','칸마다', '위아래와|이 칸의','주변보다 높은','', '라플라스','확산 없이','','u의 제곱을','v가 커지면','','두 번째 물질이','각 물질의','두 농도는','','','두 번째 물질의|첫 번째 물질의','비슷한 간격으로','','서로 다른','','각 파동의|파장에 따라','그 사이의','','','','생물의 형태와','과정에서도','','서로 다른','']
 rows=[];caps=[]
 for i,block in enumerate(src.with_suffix('.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')):
  idx,span,msg=block.strip().splitlines()
  s,e=map(ms,span.split(' --> '))
  assert int(idx)==i+1 and s<e and (not rows or s>=rows[-1]['end_ms'])
  rows.append(dict(id=i+1,start_ms=s,end_ms=e,text=msg))
  assert all(w in msg for w in splits[i].split('|')),(i,msg,splits[i])
  pos=[0]+[msg.index(word) for word in splits[i].split('|') if word]+[len(msg)]
  def split(j):
   goal=round(s+(e-s)*j/len(msg))
   return min(range(goal-300,goal+301,10),key=lambda t:abs(t-goal)/420+min(1,abs(audio[t*16-260:t*16+260]).mean()*100))
  times=[s]+list(map(split,pos[1:-1]))+[e]
  for l,r,t,u in zip(pos,pos[1:],times,times[1:]):
   v=wrap(msg[l:r].strip())
   for a,b in [('네\n칸의','\n네 칸의'),('u의\n제곱의','\nu의 제곱의'),('두\n봉우리','\n두 봉우리'),('칸마다\n작은','\n칸마다 작은')]:
    v=v.replace(a,b).replace(' \n','\n')
   assert max(map(font.getlength,v.splitlines()))<=847 and u-t>=1000,(i+1,t,u,v)
   caps.append([t,u,v])
 assert len(rows)==34 and e<=len(audio)/16<=180000
 print(len(audio)/16000,len(caps))
 (here/'timing.json').write_text(json.dumps(dict(fps=30,frames=5400,sentences=rows,captions_ms=caps),ensure_ascii=False,indent=2),encoding='utf8')
 (here/'captions.srt').write_text('\n\n'.join(f'{j+1}\n{stamp(t)} --> {stamp(u)}\n{v}' for j,(t,u,v) in enumerate(caps))+'\n',encoding='utf8')
if __name__=='__main__':prepare()


