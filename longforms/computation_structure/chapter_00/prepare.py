"""Write the approved narration, exact timing, and production specifications."""
import json, shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
texts=[
'먼저 1부터 100까지의 모든 자연수를 더하는 문제를 생각해 보겠습니다.',
'가장 직접적인 방법은 각각의 수를 순서대로 더하는 것입니다.',
'하지만 양 끝에 위치한 수들을 서로 짝지어 보면, 모든 쌍의 합이 101로 동일하다는 사실을 발견할 수 있습니다.',
'이러한 관계를 이용하면 백 개의 수를 더하는 문제를 단순한 곱셈으로 해결할 수 있습니다.',
'여기서 흥미로운 점은 우리가 해결하려는 문제는 달라지지 않았지만, 그 문제를 해결하기 위해 수행해야 하는 계산은 달라졌다는 것입니다.',
'이처럼 문제에 내재된 수학적 구조를 발견하는 과정에서 우리는 새로운 풀이 방법을 만들어 낼 수 있습니다.',
'그런데 이러한 접근을 더 복잡한 문제에도 적용할 수 있을까요?',
'그리고 아무리 풀이 방법을 개선하더라도 반드시 수행해야 하는 계산이 존재할까요?',
'이번 영상에서는 다양한 알고리즘이 만들어지는 과정을 살펴보고, 이를 통해 계산 복잡도와 P 대 NP 문제, 그리고 계산의 기본적인 규칙 자체를 바꾸는 양자 알고리즘까지 알아보겠습니다.',
'결국 우리는 문제를 해결하기 위해 무엇을 계산해야 하는 것일까요?']
ends=[3,7,14,19,26,33,37,41,53,57]
bounds=[0,3,7,14,19,26,33,41,53,57]
titles=['문제의 제시','직접적인 계산 방식','수 사이의 관계 발견','계산의 압축','동일한 문제, 다른 계산 구조','수학적 구조에서 알고리즘으로','계산의 한계에 대한 질문','영상 전체의 연구 방향','핵심 질문']
claims=['100개의 수의 합이라는 문제를 제시한다.','순차 누적합은 99회의 덧셈을 수행한다.','양 끝의 수를 짝지으면 모든 쌍의 합이 101이다.','101인 50쌍의 합은 101×50=5050이다.','동일한 문제와 결과 사이에 다른 계산 구조를 구성할 수 있다.','수학적 구조의 발견은 계산 방법의 재설계로 이어진다.','후보 개수와 반드시 필요한 계산량은 구분해야 한다.','알고리즘·복잡도·계산 모델이라는 세 연구 대상을 소개한다.','문제 해결에 필요한 계산이 무엇인지 질문한다.']
visuals=['10×10 배열, 순차 등장, 하단 합 수식.','동일 숫자 배열을 유지하고 누적합·덧셈 횟수 갱신. 6.5초에 5050과 99회.','배열의 양 끝 숫자를 이동. 1+100부터 다섯 개 중첩 곡선과 101 표시. 50+51 예시.','짝들을 101 블록 50개로 변환, 5×10 배열·괄호·곱셈·결과.','상단 문제·하단 결과 고정. 좌측 누적합 그래프, 우측 101·50 입력 곱셈 그래프.','점 배열 → 짝짓기 구조 → 연산 그래프를 좌우에 배치하고 복사 변환.','33–37초 이진 트리 5단계 확장, 37초부터 전체 구조 축소, 2^n 후보 질문.','41–45초 연산 그래프와 버터플라이, 45–49초 P⊆NP 및 미해결 표시, 49–53초 블로흐 구·회로.','희미한 그래프, 핵심 질문 두 줄, 마지막 1초 유지.']
sentences=[dict(start=a,end=b,text=s) for a,b,s in zip([0]+ends[:-1],ends,texts)]
scenes=[dict(id=f'{i+1:02}',**{'class':f'Shot{i+1:02}'},start=bounds[i],end=bounds[i+1],title=titles[i]) for i in range(9)]
(HERE/'timing.json').write_text(json.dumps(dict(duration=57,fps=30,resolution=[1920,1080],audio='not supplied; silent',sentences=sentences,scenes=scenes),ensure_ascii=False,indent=2),encoding='utf-8')
def stamp(s):return f'{s//3600:02}:{s//60%60:02}:{s%60:02},000'
def wrap(s,limit=53):
 lines=[];line=''
 for w in s.split():
  if line and len(line)+len(w)+1>limit:lines.append(line);line=w
  else:line=(line+' '+w).strip()
 return '\n'.join(lines+[line])
(HERE/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(s["start"])} --> {stamp(s["end"])}\n{wrap(s["text"])}' for i,s in enumerate(sentences))+'\n',encoding='utf-8')
(HERE/'tts_script.txt').write_text('\n\n'.join(texts)+'\n',encoding='utf-8')
(HERE/'master_script.md').write_text('# Chapter 0. 결국 우리는 무엇을 계산해야 하는가?\n\n사용자 제공 대본·종료 시각 확정. 57초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences)+'\n',encoding='utf-8')
shutil.copyfile(ROOT/'longforms/_template/scenes.yaml',HERE/'scenes.yaml')
(HERE/'scenes.yaml').write_text('title: 결국 우리는 무엇을 계산해야 하는가?\nformat: 16:9\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 57\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    spec: scenes/{s["id"]}/spec.md\n    duration_seconds: {s["end"]-s["start"]}\n' for s in scenes),encoding='utf-8')
for i,shot in enumerate(scenes):
 folder=HERE/'scenes'/shot['id'];folder.mkdir(parents=True,exist_ok=True)
 script='\n\n'.join(s['text'] for s in sentences if s['start']>=shot['start'] and s['end']<=shot['end'])
 (folder/'script.txt').write_text(script+'\n',encoding='utf-8')
 (folder/'spec.md').write_text(f'# Scene {shot["id"]}. {shot["title"]}\n\n## 목적과 핵심 주장\n\n{claims[i]}\n\n## 앞 장면에서 받은 내용\n\n{claims[i-1] if i else "없음. 문제를 바로 제시한다."}\n\n## TTS와 확정 길이\n\n{script}\n\n- 전체 기준 {shot["start"]}–{shot["end"]}초, 길이 {shot["end"]-shot["start"]}초. 사용자 종료 시각 준수.\n- 음원 미제공, 무음 제작.\n\n## 화면과 애니메이션\n\n{visuals[i]}\n\n## 화면 텍스트\n\nscene.py의 s{shot["id"]}에 정의. 전체 문장 자막은 하단 별도 영역.\n\n## 시작·종료 상태와 연결\n\n{visuals[i]}\n\n다음 장면: {titles[i+1] if i<8 else "핵심 질문 유지. Chapter 1은 별도 폴더에서 독립 영상으로 관리한다."}\n\n## 정확성 조건\n\n99회는 순차 덧셈 횟수. 최종 곱셈 1회는 101·50의 준비 계산을 제외한 표시. 2^n은 후보 개수이며 하한이 아니다. P⊆NP의 포함만 알려져 있고 같음 여부는 미해결이다. 블로흐 구는 단일 큐비트 순수 상태의 도식이다.\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 0 — 결국 우리는 무엇을 계산해야 하는가?\n\n57초 · 1920×1080 · 30fps · 9개 독립 렌더 씬 · 전체 내레이션 자막. 사용자 제공 대본과 10개 문장 종료 시각 준수. 음원 미제공으로 무음.\n\n실행: `python longforms/computation_structure/chapter_00/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_00/build.py --preview --scenes 03,05,08`\n\n결과: `exports/computation_structure_00_long.mp4`, 별도 `.srt`. 부분 수정은 `--scene 05`로 렌더 후 전체 명령으로 캐시된 나머지 씬을 재조립한다.\n\n공통 테마의 한글 text 함수와 기존 롱폼 캐시·검증·concat 도구를 재사용한다. 상단 시리즈·챕터 표시와 장면 소제목은 해석적 정수론 롱폼 기준을 적용한다. 전체 길이를 바꾸는 사후 속도 조정은 하지 않는다.\n',encoding='utf-8')
print('Prepared 57 seconds / 9 shots / 10 sentences')
