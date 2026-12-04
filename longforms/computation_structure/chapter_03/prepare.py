"""Write approved Chapter 3 production contracts and exact timings."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
texts=[
'앞서 등장했던 팩토리얼과 거듭제곱의 계산 과정을 비교해 보겠습니다.',
'팩토리얼에서는 서로 다른 수를 차례대로 곱해야 하지만, 거듭제곱에서는 동일한 수가 반복적으로 등장합니다.',
'예를 들어 어떤 수의 여덟 제곱을 구하기 위해 해당 수를 여덟 개 나열하고 일곱 번의 곱셈을 수행할 수 있습니다.',
'하지만 먼저 제곱을 계산하고, 그 결과를 다시 제곱하면 네제곱을 얻을 수 있습니다.',
'그리고 이를 한 번 더 제곱하면 단 세 번의 곱셈으로 여덟 제곱을 계산할 수 있습니다.',
'이러한 방식으로 계산을 반복하면, 곱셈을 한 번 수행할 때마다 우리가 표현할 수 있는 지수의 크기는 두 배로 증가합니다.',
'이를 이용하면 일반적인 거듭제곱 역시 지수의 로그에 비례하는 횟수의 곱셈으로 계산할 수 있습니다.',
'앞서 살펴본 페르마의 소정리가 효율적인 소수 판별 알고리즘의 기반이 될 수 있는 이유도 이러한 계산 구조에 있습니다.',
'이번에는 피보나치 수열의 계산 과정을 살펴보겠습니다.',
'피보나치 수열의 각 항은 이전 두 항의 합으로 정의됩니다.',
'이러한 관계를 그대로 따라가며 계산 과정을 펼쳐 보면, 하나의 계산이 두 개의 계산으로 분기되는 트리 형태의 구조가 만들어집니다.',
'그런데 이 구조에서 동일한 항을 계산하는 과정이 여러 위치에서 반복적으로 등장한다는 사실을 확인할 수 있습니다.',
'이제 동일한 항을 계산하는 노드들을 하나로 합치고, 해당 계산의 결과를 필요로 하는 다른 노드들과 연결해 보겠습니다.',
'그 결과 지수적으로 증가하던 계산 구조를 선형적으로 증가하는 구조로 바꿀 수 있습니다.',
'이처럼 중복되는 부분 문제의 계산 결과를 저장하고 재사용하는 것은 동적 계획법의 핵심 아이디어 중 하나입니다.',
'앞서 살펴본 거듭제곱과 피보나치 수열은 서로 다른 문제이지만, 계산 과정에 반복적으로 등장하는 구조를 활용한다는 공통점을 가지고 있습니다.',
'우리는 각각의 연산을 더 빠르게 수행한 것이 아니라, 이미 수행한 계산을 다시 수행할 필요가 없도록 계산의 구조를 바꾼 것입니다.',
'그렇다면 이미 존재하는 계산을 재사용하는 것을 넘어, 문제 전체를 재사용하기 유리한 형태로 분해할 수도 있지 않을까요?']
ends=[4,10,16,22,27,34,40,47,50,54,61,69,76,81,88,97,105,112]
bounds=[0,10,16,22,27,34,40,47,54,61,69,76,81,88,97,105,112]
titles=['팩토리얼과 거듭제곱','직접 계산의 곱셈 트리','같은 중간 계산의 병합','반복 제곱법','한 번의 곱셈, 두 배의 지수','일반적인 지수의 계산','효율적인 모듈러 거듭제곱','피보나치 수열','재귀 호출 트리','반복되는 부분 문제','트리에서 공유 계산 그래프로','지수적 증가에서 선형적 증가로','동적 계획법: 저장과 재사용','서로 다른 문제의 공통 구조','연산 그래프를 다시 구성한다','재사용하기 좋은 분해가 가능할까?']
visuals=[
'0–4초: 8!와 a^8 피연산자 배열. 4–7초: 서로 다른 수 강조. 7–10초: 동일한 a를 같은 색으로 강조.',
'10–16초: 입력 a 여덟 개, 첫 곱셈 네 개·둘째 두 개·마지막 한 개. 카운터 합계 7회.',
'16–19초: 같은 a² 네 노드 강조. 19–20.5초: 실제 위치 이동으로 한 노드에 병합. 20.5–22초: 결과를 두 입력으로 보내 a⁴ 생성.',
'22–27초: a→a²→a⁴→a⁸. 각 단계 두 입력 화살표로 같은 결과의 재사용 표시. 직접 7회→3회.',
'27–34초: 곱셈 0~5회와 지수 1~32, 직접 전개 시 피연산자 수 블록. 실제로 입력을 복제해 계산하는 것은 아님.',
'34–40초: 13=(1101)₂=8+4+1. 이미 계산한 a⁸,a⁴,a를 선택. 제곱3회+결합2회=5회. 곱셈 횟수 O(n)→O(log n).',
'40–47초: N=17,65537,1000000007에 대해 직접 곱셈과 이진 거듭제곱 비교. 각 단계 mod N, 통과가 소수 확정을 뜻하지 않음.',
'47–50초: F0~F7의 0,1,1,2,3,5,8,13. 50–54초: 2+3=5 강조와 점화식·기저값.',
'54–61초: F6 전체 재귀 트리를 레벨별 생성. F0,F1에서 중단. 호출25개·덧셈12회.',
'61–69초: 트리는 유지. F4 두 개, F3 세 개, F2 다섯 개를 같은 색으로 강조.',
'69–70초: 같은 항별 색. 70–73초: 모든 기존 노드를 항별 대표 위치로 이동하며 기존 연결선도 따라 이동. 73–75초: 중복 노드·연결선을 제거하고 결과 전달 방향의 화살표. 75–76초: 25호출→7상태, 덧셈12→5.',
'76–81초: 실제 덧셈 횟수 로그 그래프. F6:12→5, F10:88→9, F20:10945→19, F25:121392→24. 산술 연산 기준.',
'81–88초: 저장 배열에서 F3=2,F4=3을 읽어 F5=5를 계산·저장. 계산→저장→읽기→재사용.',
'88–97초: 반복 제곱과 피보나치의 두 공유 그래프 나란히. 재사용이라는 공통 관점, 알고리즘을 동일시하지 않음.',
'97–105초: 동일 입력 x의 순수 함수 f(x) 3회 평가를 실제 노드 이동으로 1회 평가·3개 소비자로 재구성.',
'105–112초: 밀집 연결 도식에서 중간 단계가 공유되는 다층 구조로 이동. 다음 장 용어나 예고 없이 분해 가능성 질문.']
sentences=[dict(start=a,end=b,text=s) for a,b,s in zip([0]+ends[:-1],ends,texts)]
scenes=[dict(id=f'{i+1:02}',**{'class':f'Shot{i+1:02}'},start=bounds[i],end=bounds[i+1],title=titles[i]) for i in range(16)]
(HERE/'timing.json').write_text(json.dumps(dict(chapter=3,duration=112,fps=30,resolution=[1920,1080],audio='not supplied; silent',sentences=sentences,scenes=scenes),ensure_ascii=False,indent=2),encoding='utf-8')
def stamp(s):return f'00:{s//60:02}:{s%60:02},000'
def wrap(s):
 lines=[];line=''
 for w in s.split():
  if line and len(line)+len(w)+1>53:lines.append(line);line=w
  else:line=(line+' '+w).strip()
 return '\n'.join(lines+[line])
(HERE/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(s["start"])} --> {stamp(s["end"])}\n{wrap(s["text"])}' for i,s in enumerate(sentences))+'\n',encoding='utf-8')
scripts=['\n\n'.join(s['text'] for s in sentences if shot['start']<=s['start'] and s['end']<=shot['end']) for shot in scenes]
(HERE/'tts_script.txt').write_text('\n\n'.join(scripts)+'\n',encoding='utf-8')
(HERE/'master_script.md').write_text('# Chapter 3. 계산의 재사용 — 반복 제곱법과 동적 계획법\n\n사용자 확정 18문장·112초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 계산의 재사용 — 반복 제곱법과 동적 계획법\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 112\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='산술 연산 횟수 기준이며 큰 정수의 비트 비용과 다르다. 일반 거듭제곱은 정수 n≥1을 대상으로 한다. 8개 입력의 곱셈 트리는 7개의 곱셈을 가지며 재사용하면 3회. a^13은 제곱3회+결합2회=5회인 구현이다. 이진 거듭제곱 횟수는 n.bit_length()-1+n.bit_count()-1. 페르마 검사의 통과는 소수를 확정하지 않는다. F0=0,F1=1이며 F6 트리는 호출25개·덧셈12회, 재사용은7개 상태·덧셈5회. 노드는 숫자 결과가 아니라 같은 항과 입력/연산에 따라 병합한다. 재귀 트리 선은 호출 의존 관계, 최종 DAG 화살표는 계산 결과 전달 방향이다. f(x) 재사용은 동일 입력·결정적·부수 효과 없는 계산을 전제로 한다.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 (p/'script.txt').write_text(scripts[i]+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {titles[i]}\n\n## 목적과 핵심 주장\n\n{visuals[i]}\n\n## 앞 장면에서 받은 내용\n\n{titles[i-1] if i else "팩토리얼과 거듭제곱의 반복 구조"}\n\n## TTS와 확정 길이\n\n{scripts[i]}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{visuals[i]} 실제 수식과 화면 텍스트는 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n공통 상단 CHAPTER 3·장면 소제목, 하단 y=-3.65 자막. 다음 장면: {titles[i+1] if i<15 else "분해 가능성 질문 유지. 미제작 소스나 음원은 가정하지 않는다."}\n\n## 정확성 조건\n\n{conditions}\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 3 — 계산의 재사용\n\n사용자 확정 18문장·112초. 16:9 1920×1080·30fps·16개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 같은 상단 챕터·소제목·하단 자막 배치.\n\n실행: `python longforms/computation_structure/chapter_03/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_03/build.py --preview --scenes 03,06,09,11,12`\n\n결과: `exports/computation_structure_03_long.mp4`와 `.srt`. `--scene 11`로 병합 장면만 독립 렌더 가능. 공통 layout.py, 한글 테마 함수, 기존 해시 캐시·검증·concat 도구를 재사용한다. 곱셈·덧셈 횟수는 비트 복잡도와 구분한다.\n',encoding='utf-8')
