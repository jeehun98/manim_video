"""Approved Chapter 1 narration and scene contracts; does not modify scene code."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
texts=[
'어떤 자연수가 소수인지 판별하는 문제를 생각해 보겠습니다.',
'가장 직접적인 방법은 2부터 해당 자연수보다 작은 모든 수를 차례대로 나누어 보는 것입니다.',
'하지만 약수는 서로 곱해져 원래의 수를 만드는 쌍으로 존재합니다.',
'이러한 약수의 쌍을 크기순으로 나타내면, 제곱근을 기준으로 서로 대응하는 구조를 확인할 수 있습니다.',
'따라서 제곱근보다 큰 약수의 존재 여부는 그보다 작은 약수를 확인하는 과정에서 이미 알 수 있습니다.',
'이러한 관계를 이용하면 자연수의 크기에 비례하던 탐색 범위를 제곱근에 비례하는 범위로 줄일 수 있습니다.',
'여기서 주목할 점은 각각의 나눗셈을 더 빠르게 수행한 것이 아니라, 수 사이의 관계를 이용해 수행할 필요가 없는 계산을 제거했다는 것입니다.',
'그런데 우리는 여전히 약수의 존재 여부를 확인하기 위해 각각의 수를 직접 나누고 있습니다.',
'그렇다면 탐색해야 하는 범위를 줄이는 것을 넘어, 탐색이라는 과정 자체를 다른 수학적 연산으로 대체할 수는 없을까요?']
ends=[4,9,13,19,25,31,40,45,52]
starts=[0]+ends[:-1]
titles=['소수 판별','직접적인 약수 탐색','약수는 쌍으로 존재한다','제곱근을 기준으로 한 대응','중복되는 탐색의 제거','탐색 공간의 축소','더 빠른 계산보다, 더 적은 계산','여전히 남아 있는 나눗셈','문제를 다른 연산으로 표현할 수 있을까?']
visuals=['37을 중심으로 소수·합성수 분기. 정답은 아직 표시하지 않는다.','2~36 후보 35개. 나머지를 계산하며 순서대로 취소. 마지막에 검사 35회.','관계 설명용 예시임을 명시하며 N=36으로 전환. 36칸의 1×36, 2×18, 3×12, 4×9, 6×6 직사각형.','약수를 정렬하고 대칭 곡선 연결. 6=√36 강조. a≤√N≤b, a≤b 표시.','작은 약수로 나눈 몫이 큰 약수임을 보여주고 큰 쪽의 재검사를 제거. 6×6 경계는 별도 표시.','37로 복귀. 35회→5회, 101은 99회→9회, 997은 995회→30회. O(N)→O(√N).','35개 mod 노드 중 7~36에 해당하는 30개 제거. 5개만 남겨 이동. 핵심 문구 강조.','37에서 mod2~mod6과 나머지 1,1,1,2,1 표시. 시험 나눗셈이라는 동일한 연산을 묶는다.','동일 판별 문제 아래 좌측 시험 나눗셈과 우측 다른 수학적 표현의 빈 공간·물음표. 윌슨 정리 예고 문구 없음.']
sentences=[dict(start=a,end=b,text=s) for a,b,s in zip(starts,ends,texts)]
scenes=[dict(id=f'{i+1:02}',**{'class':f'Shot{i+1:02}'},start=a,end=b,title=title) for i,(a,b,title) in enumerate(zip(starts,ends,titles))]
data=dict(chapter=1,duration=52,fps=30,resolution=[1920,1080],audio='not supplied; silent',sentences=sentences,scenes=scenes)
(HERE/'timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def stamp(s):return f'00:{s//60:02}:{s%60:02},000'
def wrap(s):
 lines=[];line=''
 for w in s.split():
  if line and len(line)+len(w)+1>53:lines.append(line);line=w
  else:line=(line+' '+w).strip()
 return '\n'.join(lines+[line])
(HERE/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{wrap(s)}' for i,(a,b,s) in enumerate(zip(starts,ends,texts)))+'\n',encoding='utf-8')
(HERE/'tts_script.txt').write_text('\n\n'.join(texts)+'\n',encoding='utf-8')
(HERE/'master_script.md').write_text('# Chapter 1. 탐색 공간의 축소 — 소수 판별\n\n사용자 확정 대본·종료 시각. 52초, 음원 미제공.\n\n'+'\n\n'.join(f'{a}–{b}초\n\n{s}' for a,b,s in zip(starts,ends,texts)),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 탐색 공간의 축소 — 소수 판별\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 52\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 (p/'script.txt').write_text(texts[i]+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {titles[i]}\n\n## 목적과 핵심 주장\n\n{visuals[i]}\n\n## 앞 장면에서 받은 내용\n\n{titles[i-1] if i else "없음. 소수 판별 문제를 제시한다."}\n\n## TTS와 확정 길이\n\n{texts[i]}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{visuals[i]} 세부 타임라인은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 고정 시리즈·챕터 표시, 장면 소제목. 하단 y=-3.65 전체 문장 자막. 본문만 공통 레이아웃 안에서 전환. 다음 장면: {titles[i+1] if i<8 else "새로운 수학적 표현에 대한 질문 유지"}.\n\n## 정확성 조건\n\nN≥2의 소수 판별. N=36은 약수 관계를 관찰하기 위한 별도 예시. a≤b인 약수 쌍은 a≤√N≤b. 완전제곱수의 제곱근도 검사에 포함한다. 약수 배열은 순서도이며 실제 선형 거리 비율이 아니다. 비용은 N의 값에 대한 나눗셈 횟수이며 비트 복잡도와 구분한다.\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 1 — 탐색 공간의 축소: 소수 판별\n\n사용자 확정 9문장·52초. 16:9 1920×1080·30fps·9개 독립 렌더 씬. 음원 미제공으로 무음, 전체 내레이션 자막 포함.\n\n실행: `python longforms/computation_structure/chapter_01/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_01/build.py --preview --scenes 04,06,07`\n\n출력: `exports/computation_structure_01_long.mp4` 및 `.srt`.\n\n해석적 정수론 롱폼 기준: 상단 시리즈·챕터 y=4.12/16pt, 소제목 y=3.42/30pt, 자막 y=-3.65/25pt/폭14.2. 본문은 공통 layout.py에서 상단 영역을 확보한다.\n',encoding='utf-8')
