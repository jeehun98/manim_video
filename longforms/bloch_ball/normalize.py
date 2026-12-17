from pathlib import Path
import re
from PIL import ImageFont
font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',46)
subs=[];ass=['''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,Malgun Gothic,54,&H00FFFFFF,&H00FFFFFF,&H00221309,&H00221309,-1,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text''']
def stamp(t):
 h,m,s,ms=map(int,re.split('[:,]',t));cs=round((((h*60+m)*60+s)*1000+ms)/10)
 return '%d:%02d:%02d.%02d'%(cs//360000,cs//6000%60,cs//100%60,cs%100)
for block in re.split(r'\n\s*\n',Path('bloch.srt').read_text(encoding='utf-8-sig').strip()):
 j,t,s=block.split('\n',2)
 for k,v in [('플러스 1','+1'),('마이너스 1','−1'),('2분의 1 계','1/2 계'),('90도','90°'),('45도','45°'),('루트 2','√2'),('엑스의 제곱과 제트의 제곱을 더한 값이','x² + z²이'),('엑스를 2로 나눈 값을','x/2를'),('엑스','x'),('와이','y'),('제트','z'),('코사인 세타','cos θ'),('사인 세타','sin θ'),('세타','θ'),('두 차원의','2차원의'),('세 가지라면','3가지라면'),('네 가지라면','4가지라면'),('두 가지','2가지'),('두 개의','2개의'),('세 좌표','3개 좌표'),('두 좌표','2개 좌표'),('두 번째','두 번째'),('2행 2열','2×2'),('트레이스라고','trace라고'),('양자 상태 토모그래피라고','양자 상태 토모그래피(quantum state tomography)라고'),('블로흐 공이라고','블로흐 공(Bloch ball)이라고'),('하나의 큐비트로','1 qubit로'),('x² + z²이','x² + z²의 값이')]:s=s.replace(k,v)
 if j=='79':s=s.replace('양자 상태 토모그래피라고','양자 상태 복원(quantum state tomography)이라고')
 if j=='38':s='측정 방향이 수평축과 이루는 각도를 θ라고 하면, 측정의 기댓값은 x cos θ + z sin θ로 주어집니다.'
 if j=='79':s=s.replace('양자 상태 토모그래피(quantum state tomography)라고','양자 상태 토모그래피라고')
 if j=='79':s=s.replace('양자 상태 토모그래피라고','양자 상태 복원(quantum state tomography)이라고')
 if font.getlength(s)>1580:
  spaces=[k for k,a in enumerate(s) if a==' ']
  def score(k):
   a,b=font.getlength(s[:k]),font.getlength(s[k+1:]);return abs(a-b)-370*(s[k-1]==',')-185*s[:k].endswith(('면','고','며','로','만'))+900*(max(a,b)>1740)
  k=min(spaces,key=score);k=s.index(' 선분과') if j=='132' else s.index(' −1') if j=='13' else k;s=s[:k]+'\n'+s[k+1:]
  print(j,round(max(map(font.getlength,s.splitlines()))))
 subs.append(j+'\n'+t+'\n'+s);a,b=map(stamp,t.split(' --> '))
 ass.append('Dialogue: 0,'+a+','+b+',Main,,0,0,0,,{\\pos(960,1008)}'+s.replace('\n','\\N'))
assert len(subs)==132
Path('display.srt').write_text('\n\n'.join(subs)+'\n',encoding='utf-8-sig')
Path('display.ass').write_text('\n'.join(ass),encoding='utf-8-sig')
