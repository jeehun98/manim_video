from pathlib import Path
import json,re,subprocess
import numpy as np
from PIL import ImageFont
here=Path(__file__).resolve().parent
src=here.parents[1]/'exports/쿠프만.mp3'
def save(name,value): (here/name).write_text(value.strip()+'\n',encoding='utf8')
def stamp(x):
 m,x=divmod(x,60000)
 return f'00:{m:02}:{x//1000:02},{x%1000:03}'
def ms(s):
 h,m,s,r=map(int,re.split('[:,]',s))
 return ((h*60+m)*60+s)*1000+r
font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',48)
def wrap(s):
 words=s.split()
 if font.getlength(s)<794:return s
 options=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
 return '\n'.join(min(options,key=lambda x:max(map(font.getlength,x))))
def display(s):
 return s.replace('이차원','2차원').replace('삼차원','3차원').replace('마이너스 이를','−2를')
if __name__=='__main__':
 audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','16000','-f','s16le','-']),'<i2').astype(float)
 assert abs(len(audio)/16000-179.95)<.02
 splits=['선형 미분방정식보다','표현하는|비선형 미분방정식을|변환할 수','기존 변수들의','계수 행렬이|행렬 지수함수를','첫 번째 변수의|더 이상','새로운 변수로','변수들의','시간에 따라','첫 번째 미분방정식을|첫 번째 변수의','자기 자신에','하나의 행렬로','변수를 하나|선형 미분방정식으로','운동을 표현하는','','첫 번째 좌표의|삼차원 공간에','다시 이차원|원래 비선형','새로운 좌표를|비선형성이 포함되어','','시스템의 상태를|관측함수라고','미래의 상태에서','연산자를 적용하는|각각에|선형결합을 계산하는','쿠프만 연산자는','몇 개의','자기 자신의','정의하고|다시 세제곱항을','','일반적으로','비선형 시스템을|표현하거나']
 rows=[];caps=[]
 for i,block in enumerate(src.with_suffix('.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')):
  idx,span,msg=block.strip().splitlines()
  s,e=map(ms,span.split(' --> '))
  rows.append(dict(id=i+1,start_ms=s,end_ms=e,text=msg))
  pos=[0]
  if splits[i]:
   for label in splits[i].split('|'):pos.append(msg.index(label,pos[-1]+1))
  pos.append(len(msg))
  times=[s]
  for j in pos[1:-1]:
   goal=round(s+(e-s)*j/len(msg))
   def score(t):
    k=t*16
    return abs(t-goal)/440+min(1,abs(audio[k-320:k+320]).mean()/300)
   times.append(min(range(goal-375,goal+376,5),key=score))
  times.append(e)
  for l,r,t,u in zip(pos,pos[1:],times,times[1:]):
   v=wrap(display(msg[l:r].strip()))
   caps.append([t,u,v])
   if u-t<1100 or max(map(font.getlength,v.splitlines()))>840:print(i+1,t,u,v)
 assert len(rows)==28 and e==179950
 save('timing.json',json.dumps(dict(fps=30,sentences=rows,captions_ms=caps),ensure_ascii=False,indent=2))
 save('narration.md','# 비선형 운동을 선형 연산으로 표현하는 방법｜쿠프만 연산자\n\n'+ '\n\n'.join(f"{stamp(x['start_ms'])} – {stamp(x['end_ms'])}  \n{display(x['text'])}" for x in rows))
 save('tts_script.txt','\n\n'.join(x['text'] for x in rows))
 save('captions.srt','\n\n'.join(f'{j+1}\n{stamp(t)} --> {stamp(u)}\n{v}' for j,(t,u,v) in enumerate(caps)))
 print(len(caps),len(audio)/16000)




