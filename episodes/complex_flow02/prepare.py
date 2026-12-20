import json,re,subprocess,hashlib
from pathlib import Path
import numpy as np
from PIL import ImageFont
root=Path(__file__).resolve().parents[2]
here=Path(__file__).resolve().parent
work=root/'media/complexflow02'
work.mkdir(parents=True,exist_ok=True)
src=root/'exports/제목_없음.mp3'
def save(name,value): (here/name).write_text(value.strip()+'\n',encoding='utf8')
def stamp(x):
 m,x=divmod(x,60000)
 return f'00:{m:02}:{x//1000:02},{x%1000:03}'
def ms(s):
 h,m,s,r=map(int,re.split('[:,]',s))
 return ((h*60+m)*60+s)*1000+r
def wrap(s):
 words=s.split()
 if font.getlength(s)<790:return s
 options=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
 return '\n'.join(min(options,key=lambda x:max(map(font.getlength,x))))
font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',48)
if __name__=='__main__':
 assert hashlib.sha256(src.read_bytes()).hexdigest()=='4efdca83a5ab918a7a0b8eda0d6b75ead661d80e59c8dcef69fa04a3883695cd'
 data=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-f','s16le','-']),'<i2')
 cut=round(165.48*44100); n=len(data)-179*44100
 assert 11000<n<11100 and abs(data[cut:cut+n]).max()<85
 audio=np.r_[data[:cut],data[cut+n:]]
 import wave
 with wave.open(str(work/'edited.wav'),'wb') as file:
  file.setparams((1,2,44100,0,'NONE','NONE'));file.writeframes(audio.tobytes())
 # First words of each additional subtitle in a sentence
 splits=['주변을','이 원형|주변의 유체','국소적인','라플라스|복소함수를','각각의|더하는','','','','가로 방향의|세로 방향의','이 함수를|세로 방향으로','두 복소수의','세로 방향의|타원은','원의 오른쪽','','중심을|위아래가','','라플라스|원형 장애물|날개 주변의','다시 계산할','순환하는','매끄럽게','','압력 분포가','날개의 단위|유입 속도','복잡한|날개 주변의|주요한','단순한|복잡한']
 rows=[];caps=[]
 for i,block in enumerate(src.with_suffix('.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')):
  idx,span,msg=block.strip().splitlines()
  a,b=map(ms,span.split(' --> '))
  s,e=[t-250*(t>165480) for t in (a,b)]
  rows.append(dict(id=i+1,source_ms=[a,b],start_ms=s,end_ms=e,text=msg))
  pos=[0]
  if splits[i]:
   for label in splits[i].split('|'):pos.append(msg.index(label,pos[-1]+1))
  pos.append(len(msg))
  times=[s]
  for j in pos[1:-1]:
   goal=round(s+(e-s)*j/len(msg))
   def score(t):
    k=round(t*44.1)
    return abs(t-goal)/420+min(1,abs(audio[k-700:k+700]).mean()/250)
   times.append(min(range(goal-400,goal+401,10),key=score))
  times.append(e)
  for l,r,t,u in zip(pos,pos[1:],times,times[1:]):
   v=wrap(msg[l:r].strip()).replace('쿠타\n조건','\n쿠타 조건').replace('이러한 조건을 \n','이러한 조건을\n')
   caps.append([t,u,v])
   if u-t<1050 or max(map(font.getlength,v.splitlines()))>855:print(i+1,t,u,v)
 assert len(rows)==25 and e==179000
 save('timing.json',json.dumps(dict(fps=30,cut_samples=[cut,cut+n],sentences=rows,captions_ms=caps),ensure_ascii=False,indent=2))
 save('narration.md','# 복소함수 하나로 비행기의 날개를 설계할 수 있을까?\n\n'+ '\n\n'.join(f"{stamp(x['start_ms'])} – {stamp(x['end_ms'])}  \n{x['text']}" for x in rows))
 save('tts_script.txt','\n\n'.join(x['text'] for x in rows))
 save('captions.srt','\n\n'.join(f'{j+1}\n{stamp(t)} --> {stamp(u)}\n{v}' for j,(t,u,v) in enumerate(caps)))
 print(len(caps),n)

