# Chapter 5 · 하나의 수가 무한한 차원을 만들어 낸다?

사용자 확정 34문장, 223초. 12개 독립 씬, 16:9 1080p30, 무음·전체 자막. 기존 1장의 공통 시각 요소와 씬별 렌더·해시 도구를 재사용한다.

```powershell
py -3.12 longforms/transcendental_numbers/chapter_05/prepare.py
py -3.12 longforms/transcendental_numbers/chapter_05/check.py
py -3.12 longforms/transcendental_numbers/chapter_05/build.py --preview --scene 3
py -3.12 longforms/transcendental_numbers/chapter_05/build.py
```

결과: `exports/transcendental_numbers_chapter_05_223s.mp4` 및 `.srt`. `--scene N`은 해당 장면만 렌더한다. 소스·관련 자막·레이아웃·설정의 해시가 같을 때만 재사용한다. 최종 검증 보고서는 `verification_final.json`, 배치·수학 사전 검사는 `layout_preflight.json`이다.

대본의 실제 발음은 `tts_script.txt`와 `timing.json`의 `spoken_text`, 화면용 표기는 `narration.md`, 자막, `text`에 둔다. 발화시간을 늘리지 않는다.

모든 차원은 ℚ를 기준으로 한다. 삼차 예시 x³−x−1의 기약성, 비영 원소의 나눗셈, 최소다항식 차수와 확장 차수, 평가 사상의 단사성 및 분수체 동형을 반영한다. π 거듭제곱은 Q[π]의 기저이며 Q(π) 전체의 기저로 표시하지 않는다.

내용 근거: [J.S. Milne, Fields and Galois Theory](https://www.jmilne.org/math/CourseNotes/FT461.pdf), Algebraic and transcendental elements 및 Simple extensions. Knowledge Atlas의 ‘체 확장’ 검색 결과는 없어 기존 기록의 증명으로 사용하지 않았다.
