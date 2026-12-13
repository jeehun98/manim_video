from pathlib import Path
import json,shutil
d=Path(__file__).parent
def save(n,s):(d/n).write_text(s,encoding='utf8')
def stamp(t):return f'00:{t//1800:02}:{t//30%60:02},{round(t%30*1000/30):03}'
a=0;rows=[];caps=[];tts=[];srt=''
for line in (d/'script.txt').read_text(encoding='utf-8-sig').splitlines():
 b,s=line.split(' ',1);b=int(b);tts.append(s.replace('|',' '))
 for k,v in [('아이','i'),('제이','j'),('케이','k'),('엔','n'),('알 개','r개'),('알의','r의'),('알은','r은')]:s=s.replace(k,v)
 rows.append(dict(start=a,end=b,text=s.replace('|',' ')))
 p=a*30
 for i,c in enumerate(s.split('|')):
  q=round((a+(b-a)*len('|'.join(s.split('|')[:i+1]))/len(s))*30)
  caps.append([p,q,c]);srt+=f'{len(caps)}\n{stamp(p)} --> {stamp(q)}\n{c}\n\n';p=q
 a=b
assert a==178 and len(rows)==26
save('timing.json',json.dumps(dict(duration=a,sentences=rows,captions=caps),ensure_ascii=False,indent=2))
save('tts_script.txt','\n\n'.join(tts));save('narration.md','\n\n'.join(f"{r['start']}–{r['end']}초  \n{r['text']}" for r in rows))
save('captions.srt',srt);shutil.copyfile(d/'captions.srt',d.parents[1]/'exports/tensor01.srt')
p=d.parents[1]/'scripts/render.py'
s=p.read_text(encoding='utf8')
if 'tensor01_triangle' not in s:p.write_text(s.replace('def main():','EPISODES["tensor01"] = ("episodes/tensor01_triangle/scene.py", "TriangleShort")\n\ndef main():'),encoding='utf8')
