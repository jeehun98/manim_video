"""Approved narration and exact user timing; no estimated speech durations."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
texts=[
'앞서 우리는 약수 사이의 관계를 이용하여 탐색해야 하는 범위를 줄일 수 있었습니다.',
'그런데 약수를 직접 탐색하지 않고도 어떤 수가 소수인지 판별할 수 있을까요?',
'먼저 7이라는 소수를 기준으로 나머지 연산을 수행해 보겠습니다.',
'1부터 6까지의 수를 서로 곱하고 그 나머지를 살펴보면, 각각의 수에는 곱했을 때 나머지가 1이 되는 상대가 존재합니다.',
'이러한 관계를 곱셈 역원이라고 합니다.',
'각각의 수를 자신의 역원과 짝지어 보면, 자기 자신이 역원인 1과 6을 제외한 모든 수가 서로 쌍을 이루게 됩니다.',
'따라서 이 모든 수를 곱한 결과는 7로 나누었을 때 나머지가 6이 됩니다.',
'이러한 성질은 모든 소수에 대해 일반화할 수 있으며, 반대로 합성수에서는 성립하지 않습니다.',
'이를 윌슨의 정리라고 합니다.',
'흥미로운 점은 약수의 존재 여부에 관한 문제를 나머지 체계의 곱셈 구조에 관한 문제로 바꾸었다는 것입니다.',
'하지만 실제로 이 정리를 이용하여 소수를 판별하려면, 주어진 수보다 작은 모든 자연수에 대한 곱셈을 수행해야 합니다.',
'오히려 앞서 살펴본 약수 탐색보다 더 많은 연산이 필요하게 됩니다.',
'즉, 문제를 해결할 수 있는 새로운 수학적 조건을 발견했지만, 그것이 더 효율적인 풀이 방법으로 이어진 것은 아닙니다.',
'이번에는 소수의 나머지 체계에서 나타나는 또 다른 성질을 살펴보겠습니다.',
'페르마의 소정리에 따르면, 소수와 서로소인 정수를 해당 소수보다 하나 작은 수만큼 거듭제곱하면, 그 나머지는 항상 1이 됩니다.',
'물론 이러한 조건을 만족하는 합성수도 존재하기 때문에, 이 성질만으로 소수임을 확정할 수는 없습니다.',
'하지만 여기서 주목할 부분은 앞서 등장했던 팩토리얼이 거듭제곱이라는 다른 형태의 연산으로 바뀌었다는 것입니다.',
'두 표현 모두 수많은 곱셈으로 이루어져 있지만, 각각의 계산이 이루어지는 구조에는 중요한 차이가 존재합니다.',
'그렇다면 이러한 차이를 이용해 우리가 실제로 수행해야 하는 곱셈의 횟수를 줄일 수 있지 않을까요?']
ends=[4,9,13,21,23,30,35,41,43,49,57,61,68,73,81,87,95,101,107]
bounds=[0,9,13,23,30,35,43,49,61,68,73,81,87,95,101,107]
titles=['약수 탐색에서 새로운 표현으로','7을 법으로 하는 나머지 체계','곱셈 역원의 발견','역원끼리 짝짓기','곱셈 구조가 결정하는 나머지','윌슨의 정리','같은 문제, 다른 수학적 표현','새로운 표현의 계산 비용','정확한 조건과 효율적인 계산','곱셈이 만드는 순열','페르마의 소정리','조건 만족이 소수를 보장하지 않는다','팩토리얼에서 거듭제곱으로','서로 다른 값, 반복되는 값','같은 계산을 다시 해야 할까?']
visuals=[
'0–4초: 제곱근 이하 다섯 mod 노드를 유지. 4–9초: 판별 문제 아래 기존 약수 탐색과 새로운 표현의 빈 공간.',
'9–13초: 0~6 원형 나머지 배열. 7↦0, 8↦1, 9↦2, 0은 흐리게 표시.',
'13–17초: mod7 곱셈표 행·열과 값 등장. 17–21초: 행별로 1이 되는 셀 강조. 21–23초: 역원 정의와 2·4, 3·5, 6·6 예시.',
'23–25초: 1~6 배열. 25–27초: 2↔4, 3↔5 연결. 27–30초: 1·6 자기 역원 루프와 6≡−1 표시.',
'30–35초: 전체 곱을 역원 쌍으로 재배치. 쌍을 각각 1로 바꿔 6≡−1 (mod7) 도출.',
'35–39초: mod7·mod8 곱셈표 비교. 39–41초: mod8의 2·4·6에는 역원 없음. 41–43초: N≥2인 윌슨 필요충분조건.',
'43–49초: 판별 문제 고정. 약수 탐색 노드에서 모듈러 곱셈의 구조로 화살표. 효율성 주장은 하지 않음.',
'49–57초: 36! mod37 순차 곱셈 그래프, 매 단계 나머지를 취함. 57–61초: 37·101·1009의 곱셈 수와 시험 나눗셈 수 비교.',
'61–68초: 정확한 필요충분조건과 직접 계산의 선형 연산 횟수 분리. 수학적 정확성과 효율성 구별.',
'68–73초: 1~6에 3을 곱한 나머지가 3,6,2,5,1,4. 순서만 바뀜을 표현.',
'73–77초: 변환된 원소의 곱에서 3^6·6! 추출. 77–79초: 역원이 있는 6! 약분. 79–81초: 소수 p·gcd(a,p)=1 조건 아래 일반식.',
'81–87초: 7과 341의 밑2 검사. 341=11×31인데 2^340≡1. 특정 밑의 통과는 소수를 확정하지 않음.',
'87–95초: (N−1)!의 서로 다른 피연산자와 a^(N−1)의 같은 피연산자를 두 행으로 비교. 조건의 논리적 강도는 다름을 보조 표시.',
'95–101초: 1~8 짝의 결과 2,12,30,56과 같은 a의 짝 결과 a² 네 개를 나란히 표시.',
'101–107초: a 여덟 개의 곱셈 트리. a² 네 개와 a⁴ 두 개를 강조하고 동일 중간값의 재사용 가능성 질문. 병합은 아직 수행하지 않음.']
sentences=[dict(start=a,end=b,text=s) for a,b,s in zip([0]+ends[:-1],ends,texts)]
scenes=[dict(id=f'{i+1:02}',**{'class':f'Shot{i+1:02}'},start=bounds[i],end=bounds[i+1],title=titles[i]) for i in range(15)]
(HERE/'timing.json').write_text(json.dumps(dict(chapter=2,duration=107,fps=30,resolution=[1920,1080],audio='not supplied; silent',sentences=sentences,scenes=scenes),ensure_ascii=False,indent=2),encoding='utf-8')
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
(HERE/'master_script.md').write_text('# Chapter 2. 문제의 재표현 — 윌슨의 정리와 페르마의 소정리\n\n사용자 확정 19문장·107초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 문제의 재표현 — 윌슨의 정리와 페르마의 소정리\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 107\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='N≥2. 윌슨은 필요충분조건. p=2에서도 성립하며 1과 −1이 같다. 페르마는 p 소수·gcd(a,p)=1일 때의 필요조건. 341은 밑2 유사소수. 6!의 역원이 있어야 mod7 약분 가능. 계산 횟수는 팩토리얼의 직접 순차 구현에서 1을 초깃값으로 두고 2~N−1을 곱하는 N−2회이며, 각 단계 mod연산도 별도로 필요하다. 나눗셈·모듈러 곱셈 단위 비용을 같다고 가정하지 않는다. N값에 대한 연산 횟수와 입력 비트 복잡도를 구별한다. 모든 팩토리얼 알고리즘에 대한 하한은 주장하지 않는다.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 (p/'script.txt').write_text(scripts[i]+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {titles[i]}\n\n## 목적과 핵심 주장\n\n{visuals[i]}\n\n## 앞 장면에서 받은 내용\n\n{titles[i-1] if i else "이전 장의 마지막 판별 문제와 mod 노드"}\n\n## TTS와 확정 길이\n\n{scripts[i]}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{visuals[i]} 세부 수식과 타임라인은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 CHAPTER 2 고정 표시와 장면별 소제목. 하단 y=-3.65 전체 문장 자막. 다음 장면: {titles[i+1] if i<14 else "중복된 중간값을 남기고 종료. 다음 장 소스나 음원은 가정하지 않음."}\n\n## 수학적 조건과 과장 방지\n\n{conditions}\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 2 — 문제의 재표현: 윌슨의 정리와 페르마의 소정리\n\n사용자 확정 19문장·107초. 16:9 1920×1080·30fps·15개 독립 렌더 씬. 음원 미제공으로 무음, 전체 내레이션 자막 포함.\n\n실행: `python longforms/computation_structure/chapter_02/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_02/build.py --preview --scenes 03,04,06,08,11,14,15`\n\n출력: `exports/computation_structure_02_long.mp4` 및 `.srt`.\n\n앞 두 장과 같은 상단 챕터·장면 소제목·하단 자막 배치. 공통 layout.py, 한글 테마 함수, 기존 씬별 해시 캐시·길이/해상도/fps검증·concat 도구 재사용. 단순 구현의 계산 횟수 비교이며 빠른 팩토리얼 알고리즘의 부재나 하한을 주장하지 않는다.\n',encoding='utf-8')
