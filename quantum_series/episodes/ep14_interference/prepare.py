from pathlib import Path
import json
D=Path(__file__).parent
def put(n,s):(D/n).write_text(s,encoding='utf8')
def stamp(f):return f'00:{f//1800:02}:{f//30%60:02},{round(f%30*1000/30):03}'
rows=[];caps=[];srt='';a=0
for line in (D/'script.txt').read_text(encoding='utf-8-sig').splitlines():
 b,s=line.split(' ',1);b=int(b)
 rows.append(dict(start=a,end=b,text=s.replace('|',' ').replace('/',' ')))
 p=a*30
 for i,c in enumerate(s.split('|')):
  q=round((a+(b-a)*len('|'.join(s.split('|')[:i+1]))/len(s))*30)
  c=c.replace('/','\n').replace('퍼센트','%')
  caps.append([p,q,c]);srt+=f'{len(caps)}\n{stamp(p)} --> {stamp(q)}\n{c}\n\n';p=q
 a=b
assert len(rows)==35 and a==170
put('timing.json',json.dumps(dict(duration=a,sentences=rows,captions=caps),ensure_ascii=False,indent=2))
put('captions.srt',srt)
put('narration.md','\n\n'.join(f"{r['start']}–{r['end']}초  \n{r['text']}" for r in rows))
put('tts_script.txt','\n\n'.join(r['text'].replace('0.25','영 점 이오').replace('0.5','영 점 오').replace('100퍼','백 퍼').replace('50퍼','오십 퍼').replace('25퍼','이십오 퍼').replace('0','영').replace('1','일') for r in rows))
