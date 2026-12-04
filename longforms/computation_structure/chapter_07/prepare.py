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
(HERE/'master_script.md').write_text('# Chapter 7. 계산 구조의 크기를 연구한다 — 산술 회로와 VP vs VNP\n\n사용자 확정 33문장·213초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 계산 구조의 크기를 연구한다 — 산술 회로와 VP vs VNP\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 213\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='연산게이트만크기에포함하고입력·상수는제외하는교육용관례. 연구원고의입력포함관례와점근분류는같음. ac+ad+bc+bd와(a+b)(c+d)는다항식으로동일. 7과3은선택한회로의규모이며최소성증명은아님. det·perm비교는유리수·실수체,표수2에서는동일. perm항의계수+1과항값양수를구분. n!항은n!연산하한의증명이아님. 수치Gaussian소거와나눗셈없는다항크기det회로를구분. VP·VNP는고정체위의다항식가족,변수수·차수·증거변수수도다항제한. x는합산후남는기호변수, y는0/1합산변수. 공개11월원고와형식화자료결과를소개하며독립전체증명검증은아님. 일반PvsNP결과로해석하지않음.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 script='\n\n'.join(a['text'] for a in sentences if s['start']<=a['start'] and a['end']<=s['end'])
 (p/'script.txt').write_text(script+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {s["title"]}\n\n## 목적과 핵심 주장\n\n{s["visual"]}\n\n## 앞 장면에서 받은 내용\n\n{scenes[i-1]["title"] if i else "동일한 문제의 서로 다른 알고리즘"}\n\n## TTS와 확정 길이\n\n{script}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 확정 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{s["visual"]} 세부 시간과 수식은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 CHAPTER 7와 장면 소제목, 하단 y=-3.65 전체 문장 자막. 다음 장면: {scenes[i+1]["title"] if i+1<len(scenes) else "ETH의 역사적 연구 동기 소개로 종료. 다음 장 소스나 음원은 가정하지 않음."}\n\n## 정확성 조건\n\n{conditions}\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 7 — 산술 회로와 VP vs VNP\n\n사용자 확정 33문장·213초. 16:9 1920×1080·30fps·24개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.\n\n실행: `python longforms/computation_structure/chapter_07/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_07/build.py --preview --scenes 03,05,08,11,12,16,19,20,24`\n\n결과: `exports/computation_structure_07_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. 회로 동치·행 연산·순열·VNP 다항식 합 검증은 verify_math.py. 출처 확인: 2026-12-04. [OpenAI 11월23일 원고 안내](https://github.com/openai/math/blob/main/preprints/VP-and-VNP-are-different-November-23-2026/README.md), [Anthropic 공식 자료](https://github.com/anthropics/formal-math/blob/main/vp-vnp/README.md), [VP·VNP 정의](https://github.com/anthropics/formal-math/blob/main/vp-vnp/Statement.lean). 공개 원고의 결과와 교육용 예시를 구분하며 증명 전체를 독립적으로 재검증한 것은 아니다.\n',encoding='utf-8')
