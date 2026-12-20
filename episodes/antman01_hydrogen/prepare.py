from pathlib import Path
import json,re,subprocess
import numpy as np
from PIL import ImageFont
here=Path(__file__).resolve().parent
src=here.parents[1]/'exports/엔트맨_크기.mp3'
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
if __name__=='__main__':
 audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','16000','-f','s16le','-']),'<i2').astype(float)
 assert abs(len(audio)/16000-179)<.02
 splits=['우리 몸의','원자핵이','거리를|우리 몸을','수소 원자를','인력이|전기적','', '파동의 성질','운동량이','파동으로','공간 전체에','진폭이|전자를 발견할','', '중앙에서','중심에서|마루와','', '', '파동들이','진동 횟수인','', '더 다양한','하이젠베르크의','','크기를|운동량의','네 배로','그 절댓값이','알이라고|각각','위치에너지의','운동에너지가|전체 에너지가','전자 분포를|최소가|약 0.053','보어 반지름','전자의 파동을','운동량의|그 결과','원자핵 주변의|앤트맨처럼']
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
   v=wrap(msg[l:r].strip().replace('알이라고','r이라고'))
   caps.append([t,u,v])
   if u-t<1100 or max(map(font.getlength,v.splitlines()))>840:print(i+1,t,u,v)
 assert len(rows)==33 and e==179001
 save('timing.json',json.dumps(dict(fps=30,sentences=rows,captions_ms=caps),ensure_ascii=False,indent=2))
 save('narration.md','# 원자를 줄이면 우리 몸도 작아질까?\n\n'+ '\n\n'.join(f"{stamp(x['start_ms'])} – {stamp(x['end_ms'])}  \n{x['text'].replace('알이라고','r이라고')}" for x in rows))
 save('tts_script.txt','\n\n'.join(x['text'].replace('0.053나노미터','영 점 영오삼 나노미터') for x in rows))
 save('captions.srt','\n\n'.join(f'{j+1}\n{stamp(t)} --> {stamp(u)}\n{v}' for j,(t,u,v) in enumerate(caps)))
 print(len(caps),len(audio)/16000)


