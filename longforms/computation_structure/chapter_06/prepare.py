"""Derive narration documents and scene contracts from approved timing.json."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
d=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
sentences=d['sentences'];scenes=d['scenes']
def stamp(s):return f'00:{s//60:02}:{s%60:02},000'
def wrap(s):
 lines=[];line=''
 for w in s.split():
  if line and len(line)+len(w)+1>53:lines.append(line);line=w
  else:line=(line+' '+w).strip()
 return '\n'.join(lines+[line])
(HERE/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(s["start"])} --> {stamp(s["end"])}\n{wrap(s["text"])}' for i,s in enumerate(sentences))+'\n',encoding='utf-8')
(HERE/'tts_script.txt').write_text('\n\n'.join(s['text'] for s in sentences)+'\n',encoding='utf-8')
(HERE/'master_script.md').write_text('# Chapter 6. 계산의 한계라고 생각했던 것 — 지수 시간 가설(ETH)\n\n사용자 확정 27문장·180초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 계산의 한계라고 생각했던 것 — 지수 시간 가설(ETH)\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 180\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='n은 변수 개수이며 전체 입력 길이와 구분. 3-CNF 절은 최대3리터럴. 후보2ⁿ개는 하한증명이아님. 2^√n은예시이고준지수전체가아님. 다항시간도준지수범주에포함. ETH는역사적가설이며2026공개원고는출처를명시. 작은einsum및행렬순서예시는공개알고리즘아님. 공유변수는δ복사텐서로동일값강제. 곱은AND,합은개수이며실제예시Z10을전수검사. 2^O(nloglogn/√logn)의상수와다항인자를생략. 실제규모속도개선보장및PNP해결로해석하지않음. 회로크기는연산게이트만3개로센다.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 script='\n\n'.join(a['text'] for a in sentences if s['start']<=a['start'] and a['end']<=s['end'])
 (p/'script.txt').write_text(script+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {s["title"]}\n\n## 목적과 핵심 주장\n\n{s["visual"]}\n\n## 앞 장면에서 받은 내용\n\n{scenes[i-1]["title"] if i else "동일한 문제의 서로 다른 알고리즘"}\n\n## TTS와 확정 길이\n\n{script}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 확정 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{s["visual"]} 세부 시간과 수식은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 CHAPTER 6와 장면 소제목, 하단 y=-3.65 전체 문장 자막. 다음 장면: {scenes[i+1]["title"] if i+1<len(scenes) else "ETH의 역사적 연구 동기 소개로 종료. 다음 장 소스나 음원은 가정하지 않음."}\n\n## 정확성 조건\n\n{conditions}\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 6 — 지수 시간 가설과 텐서 계산\n\n사용자 확정 27문장·180초. 16:9 1920×1080·30fps·21개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.\n\n실행: `python longforms/computation_structure/chapter_06/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_06/build.py --preview --scenes 06,07,11,12,13,15,16,18,21`\n\n결과: `exports/computation_structure_06_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. SAT 진리표·복사텐서·순차소거·행렬결합 검증은 verify_math.py. 출처 확인: 2026-12-04. [OpenAI 발표](https://openai.com/index/building-scientific-understanding-with-academic-communities/), [Anthropic 공식 자료](https://github.com/anthropics/formal-math/blob/main/eth/README.md), [Anthropic 원고](https://hexagonmath.org/2610.00577v1). 공개 자료의 결과와 교육용 계산을 구분하며 증명 전체를 독립 재검증한 것은 아니다.\n',encoding='utf-8')
