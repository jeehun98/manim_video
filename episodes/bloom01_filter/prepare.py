from pathlib import Path
import json,re,subprocess
import numpy as np
from PIL import ImageFont
here=Path(__file__).resolve().parent
src=here.parents[1]/'exports/확률_저장.mp3'
def save(name,value): (here/name).write_text(value.strip()+'\n',encoding='utf8')
def stamp(x):
 m,x=divmod(x,60000)
 return f'00:{m:02}:{x//1000:02},{x%1000:03}'
def ms(s):
 h,m,s,r=map(int,re.split('[:,]',s))
 return ((h*60+m)*60+s)*1000+r
font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',48)
def wrap(s):
 for first in ['이러한 오류를','문자 A를 각각의','그런데 놀랍게도','오류 확률과','이때 거짓 양성 확률은','필요한 저장 공간은','확률을 이용하여','즉, 배열의 절반 정도가']:
  if s.startswith(first+' '):return first+'\n'+s[len(first)+1:]
 words=s.split()
 if font.getlength(s)<794:return s
 options=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
 return '\n'.join(min(options,key=lambda x:max(map(font.getlength,x))))
def display(s):
 for a,b in [('영 점 팔이 퍼센트','0.82%'),('일 점 이오 메가바이트','1.25MB'),('영으로','0으로'),('영일','0일'),('영입니다','0입니다'),('일입니다','1입니다'),('일로','1로'),('일일 확률','1일 확률'),('일이 된다면','1이 된다면'),('에이','A'),('문자 비','문자 B'),('와 비가','와 B가'),('문자 디','문자 D'),('문자 씨','문자 C'),('엠이고','m이고'),('일에서 엠분의 일을','1에서 1/m을'),('엔 개','n개'),('케이 개','k개'),('엔 케이 제곱','nk제곱'),('케이 제곱','k제곱'),('이분의 일','1/2'),('백만 개','100만 개'),('십 비트','10비트'),('일곱 개','7개')]:
  s=s.replace(a,b)
 return s
if __name__=='__main__':
 audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-ac','1','-ar','16000','-f','s16le','-']),'<i2').astype(float)
 assert abs(len(audio)/16000-178.9)<.02
 splits=['일정한','확률을','','비트 배열을','배열의|세 개의','반환된','','','이전에','한 곳의','확실하게','문자 씨를','','우연히','','수학적으로','각 위치가|한 번의|일에서','케이 개의|이 값을|특정 위치가','이를 다시|거짓 양성','오류가','확인해야','더 많은','어떤 데이터를','그래프로','일정한','최적의','흥미로운','정확히','거짓 양성','각각|최적의','필요한','','블룸 필터를','불필요한|존재할|실제 데이터를','완벽한|오류 확률과|수학적으로']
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
 assert len(rows)==35 and e==178901
 save('timing.json',json.dumps(dict(fps=30,sentences=rows,captions_ms=caps),ensure_ascii=False,indent=2))
 save('narration.md','# 오류를 허용하면 얼마나 아낄까?\n\n'+ '\n\n'.join(f"{stamp(x['start_ms'])} – {stamp(x['end_ms'])}  \n{display(x['text'])}" for x in rows))
 save('tts_script.txt','\n\n'.join(x['text'] for x in rows))
 save('captions.srt','\n\n'.join(f'{j+1}\n{stamp(t)} --> {stamp(u)}\n{v}' for j,(t,u,v) in enumerate(caps)))
 print(len(caps),len(audio)/16000)



