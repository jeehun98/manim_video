from pathlib import Path
import json
D=Path(__file__).parent
def save(p,s):(D/p).write_text(s,encoding='utf8')
raw=(D/'script.txt').read_text(encoding='utf8').strip()
sentences=[];captions=[];a=0
for row in raw.splitlines():
 b,s=row.split(' ',1);b=int(b);s=s.replace('|',' ')
 sentences.append([a,b,s])
 parts=row.split(' ',1)[1].split('|')
 k=a*30
 for i,p in enumerate(parts):
  j=round(30*(a+(b-a)*sum(map(len,parts[:i+1]))/sum(map(len,parts))))
  captions.append([k,j,p]);k=j
 a=b
save('timing.json',json.dumps(dict(sentences=sentences,captions=captions),ensure_ascii=False,indent=1))
save('narration.md','\n\n'.join(f'{a}–{b}초  \n{s}' for a,b,s in sentences))
def speak(s):
 return s.replace('A','에이').replace('B','비').replace('C','씨').translate(str.maketrans('0123456789','영일이삼사오육칠팔구'))
save('tts_script.txt','\n\n'.join(speak(s) for a,b,s in sentences))
def stamp(f):
 m,r=divmod(round(f*1000/30),60000)
 return f'00:{m:02}:{r//1000:02},{r%1000:03}'
save('captions.srt',''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(captions)))

