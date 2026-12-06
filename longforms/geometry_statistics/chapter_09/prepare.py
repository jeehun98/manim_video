"""Preserve the supplied final narration and exact sentence endpoints."""
from pathlib import Path
import json
H=Path(__file__).resolve().parent
src=Path(r'C:\Users\as042\.codex\attachments\221259df-418d-486d-9080-df57f2126b27\붙여넣은 텍스트.txt').read_text(encoding='utf-8')
texts=[s[2:].strip() for s in src.splitlines() if s.startswith('> ')]
ends=[2,10,17,30,36,43,51,59,66,76,81,86,94]
titles=['영상의 처음으로 돌아가기','평균 제거와 공간의 차원','데이터가 존재하는 공간의 구조','하나의 기하학으로 연결되는 통계량','성질의 이해에서 방법의 구성으로','평균의 정사영에서 회귀분석으로','정사영 공간 자체를 선택하는 문제','기하학적 구조에서 분석 방법으로','행렬을 계산하는 도구를 넘어','데이터를 이해하는 수학적 언어','처음에는 주어진 공간에 데이터를 표현했다','이제는 데이터에 적합한 공간을 구성한다','공간을 바라보는 관점이 새로운 방법을 만든다']
assert len(texts)==len(ends)==13
rows=[];start=0
for i,(s,end,title) in enumerate(zip(texts,ends,titles),1):
 rows.append(dict(id=f'{i:02}',start=start,end=end,text=s,title=title,claim=title,**{'class':f'Shot{i:02}'}));start=end
(H/'timing.json').write_text(json.dumps(dict(chapter=9,duration=94,fps=30,scenes=rows,sentences=rows),ensure_ascii=False,indent=2),encoding='utf-8')
def stamp(t):return f'00:{t//60:02}:{t%60:02},000'
(H/'captions.srt').write_text('\n\n'.join(f'{i}\n{stamp(r["start"])} --> {stamp(r["end"])}\n{r["text"]}' for i,r in enumerate(rows,1))+'\n',encoding='utf-8')
script='# Chapter 9. 통계학에서 발견하는 기하학적 구조\n\n'+''.join(f'## {r["id"]}. {r["start"]}–{r["end"]}초 · {r["title"]}\n\n{r["text"]}\n\n' for r in rows)
for n in ['master_script.md','narration.md']:(H/n).write_text(script,encoding='utf-8')
(H/'tts_script.txt').write_text('\n\n'.join(texts)+'\n',encoding='utf-8')
(H/'storyboard.md').write_text(src,encoding='utf-8')
(H/'scenes.yaml').write_text('chapter: 9\nduration: 94\nscenes:\n'+''.join(f'  - id: "{r["id"]}"\n    start: {r["start"]}\n    end: {r["end"]}\n    class: {r["class"]}\n' for r in rows),encoding='utf-8')
for r in rows:
 d=H/'scenes'/r['id'];d.mkdir(parents=True,exist_ok=True)
 (d/'script.txt').write_text(r['text']+'\n',encoding='utf-8')
 (d/'spec.md').write_text(f'# {r["title"]}\n\n주장: {r["claim"]}\n\n확정 시간 {r["start"]}–{r["end"]}초. 클래스 {r["class"]}, 독립 렌더 `py -3.12 longforms/geometry_statistics/chapter_09/build.py --scene {r["id"]}`.\n\n참고: ../../storyboard.md, ../../timing.json. 관측 공간의 열벡터와 변수 공간의 관측점을 구별하고 본문과 자막 영역을 분리한다. 음원 미제공으로 무음.\n',encoding='utf-8')
