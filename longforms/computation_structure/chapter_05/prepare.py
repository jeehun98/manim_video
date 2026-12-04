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
(HERE/'master_script.md').write_text('# Chapter 5. 문제의 난이도를 정의한다 — 계산 복잡도와 P vs NP\n\n사용자 확정 36문장·225초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 문제의 난이도를 정의한다 — 계산 복잡도와 P vs NP\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 225\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='입력 크기 n은 입력의 표현 길이. P·NP는 판별 문제의 집합이며 NP가 비다항 시간을 뜻하지 않는다. NP 증거 길이와 검증 시간은 입력 길이에 다항식으로 제한된다. Yes에는 승인되는 증거가 하나 이상, No에는 승인되는 증거가 없다. No의 짧은 증거를 요구하지 않는다. P⊆NP만 알려져 있고 두 가능한 세계는 가정. SAT예시는 설명용2-CNF이며 NP-완전성은 일반SAT에 관한 주장. 환원은 L→SAT 방향이며 Yes/No 보존의 다항시간 many-one 환원. 3색칠 인코딩은 정점별정확히한색과 인접정점다른색 조건을 모두 포함. NP-완전은 NP소속+NP-hard. 지수후보수는 모든알고리즘의 지수하한 증명이 아님. ETH는 역사적 연구 동기만 소개하며 최신 발표의 검증 상태를 확정하지 않는다.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 script='\n\n'.join(a['text'] for a in sentences if s['start']<=a['start'] and a['end']<=s['end'])
 (p/'script.txt').write_text(script+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {s["title"]}\n\n## 목적과 핵심 주장\n\n{s["visual"]}\n\n## 앞 장면에서 받은 내용\n\n{scenes[i-1]["title"] if i else "동일한 문제의 서로 다른 알고리즘"}\n\n## TTS와 확정 길이\n\n{script}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 확정 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{s["visual"]} 세부 시간과 수식은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 CHAPTER 5와 장면 소제목, 하단 y=-3.65 전체 문장 자막. 다음 장면: {scenes[i+1]["title"] if i+1<len(scenes) else "ETH의 역사적 연구 동기 소개로 종료. 다음 장 소스나 음원은 가정하지 않음."}\n\n## 정확성 조건\n\n{conditions}\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 5 — 계산 복잡도와 P vs NP\n\n사용자 확정 36문장·225초. 16:9 1920×1080·30fps·25개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.\n\n실행: `python longforms/computation_structure/chapter_05/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_05/build.py --preview --scenes 05,08,12,15,18,20,24`\n\n결과: `exports/computation_structure_05_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. SAT 대입·그래프 인코딩·환원 보존 검증은 verify_math.py. 정의 참고: [Clay 공식 설명](https://www.claymath.org/millennium/p-vs-np/), [Cook–Levin 강의](https://www.andrew.cmu.edu/course/15-251/Lectures/lecture24.pdf). P vs NP 미해결 현황 확인: 2026-12-04.\n',encoding='utf-8')
