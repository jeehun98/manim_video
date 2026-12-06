"""Create production metadata from the supplied, finalized narration."""
from pathlib import Path
import json, shutil, re
HERE=Path(__file__).resolve().parent
SOURCE=Path(r'C:\Users\as042\.codex\attachments\27ffecb9-19f3-4916-9bd7-94b46057a78b\붙여넣은 텍스트.txt')
text=SOURCE.read_text(encoding='utf-8')
sentences=[s[2:].strip() for s in text.splitlines() if s.startswith('> ')]
ends=[5,12,20,27,33,37,43,48,53,60,69,77,80,83,91,95,101,107,116,119,123,129,140,142,150,157,166,170,177,183,186,192,201,207,213,220,223,230,237,246,252,261,269,279,282,288,296]
titles=['같은 데이터, 다른 공간','각 행을 하나의 점으로','데이터의 중심을 원점으로','두 좌표를 하나로','기존 좌표축을 선택하면','새로운 방향을 선택할 수 있다','원점을 지나는 직선 위로','직선 위의 하나의 좌표','정사영 방향을 회전하면','방향에 따라 달라지는 분포','작은 분산과 보존되는 변동','분산이 가장 큰 방향','방향을 수학적으로 구하기','길이가 1인 방향 벡터','내적으로 구하는 정사영 좌표','모든 좌표를 하나의 벡터로','데이터 행렬과 방향의 곱','정사영 좌표의 평균은 0','벡터의 길이에서 표본분산으로','표본분산을 행렬식으로','전치행렬과 원래 행렬의 곱','열벡터 사이의 내적','분산과 공분산이 모인 행렬','공분산행렬','하나의 행렬로 연결된 통계량','방향에 따른 분산','단위벡터 위에서 최대화','공분산행렬의 고유값과 고유벡터','서로 직교하는 단위 고유벡터','고유벡터들의 선형결합','고유벡터 기저에서 전개','직교성으로 사라지는 교차항','고유값과 성분의 제곱','길이 1이라는 제약','고유값의 가중평균','가장 큰 고유값의 방향','제1주성분 방향','제2주성분 방향','변동의 순서로 만드는 좌표계','새 좌표계의 공분산은 대각행렬','주성분 좌표로 표현하기','변동이 작은 방향의 좌표 제거','전체 분산 중 보존되는 비율','3차원 데이터를 2차원으로','주성분 분석을 이용한 차원 축소','작은 분산에도 중요한 정보가 있다','분산을 보존하는 좌표의 선택']
assert len(sentences)==len(ends)==len(titles)==47
rows=[];start=0
for i,(s,end,title) in enumerate(zip(sentences,ends,titles),1):
 rows.append(dict(id=f'{i:02}',start=start,end=end,text=s,title=title,claim=title,**{'class':f'Shot{i:02}'}));start=end
(HERE/'timing.json').write_text(json.dumps(dict(chapter=8,duration=296,fps=30,scenes=rows,sentences=rows),ensure_ascii=False,indent=2),encoding='utf-8')
def stamp(t):return f'{t//3600:02}:{t//60%60:02}:{t%60:02},000'
(HERE/'captions.srt').write_text('\n\n'.join(f'{i}\n{stamp(r["start"])} --> {stamp(r["end"])}\n{r["text"]}' for i,r in enumerate(rows,1))+'\n',encoding='utf-8')
script='# Chapter 8. 주성분 분석\n\n'+''.join(f'## {r["id"]}. {r["start"]}–{r["end"]}초 · {r["title"]}\n\n{r["text"]}\n\n' for r in rows)
for name in ['master_script.md','narration.md']:(HERE/name).write_text(script,encoding='utf-8')
(HERE/'tts_script.txt').write_text('\n\n'.join(sentences)+'\n',encoding='utf-8')
(HERE/'storyboard.md').write_text(text,encoding='utf-8')
(HERE/'scenes.yaml').write_text('chapter: 8\nduration: 296\nscenes:\n'+''.join(f'  - id: "{r["id"]}"\n    start: {r["start"]}\n    end: {r["end"]}\n    class: {r["class"]}\n' for r in rows),encoding='utf-8')
for r in rows:
 d=HERE/'scenes'/r['id'];d.mkdir(parents=True,exist_ok=True)
 (d/'script.txt').write_text(r['text']+'\n',encoding='utf-8')
 (d/'spec.md').write_text(f'# {r["title"]}\n\n주장: {r["claim"]}\n\n시간: {r["start"]}–{r["end"]}초. 사용자 확정 문장 종료 시각 준수.\n\n독립 렌더: `py -3.12 build.py --scene {r["id"]}`\n\n입력: ../../timing.json, ../../storyboard.md. 클래스: {r["class"]}.\n\n동일한 중심화 데이터와 실제 공분산을 사용한다. 본문 y > -2.85, 자막은 별도 하단 영역. 음원 미제공으로 무음.\n',encoding='utf-8')
