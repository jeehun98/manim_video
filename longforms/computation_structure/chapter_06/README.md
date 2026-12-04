# Chapter 6 — 지수 시간 가설과 텐서 계산

사용자 확정 27문장·180초. 16:9 1920×1080·30fps·21개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.

실행: `python longforms/computation_structure/chapter_06/build.py`

대표 씬: `python longforms/computation_structure/chapter_06/build.py --preview --scenes 06,07,11,12,13,15,16,18,21`

결과: `exports/computation_structure_06_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. SAT 진리표·복사텐서·순차소거·행렬결합 검증은 verify_math.py. 출처 확인: 2026-12-04. [OpenAI 발표](https://openai.com/index/building-scientific-understanding-with-academic-communities/), [Anthropic 공식 자료](https://github.com/anthropics/formal-math/blob/main/eth/README.md), [Anthropic 원고](https://hexagonmath.org/2610.00577v1). 공개 자료의 결과와 교육용 계산을 구분하며 증명 전체를 독립 재검증한 것은 아니다.

검증 완료: 180.000초·5,400프레임·1920×1080·30fps·무음. 확정 원문 27문장과 종료 시각 일치, 21씬의 본문·제목 경계 및 전체 자막 범위 통과. FFmpeg 전체 디코딩 통과. 16개 조합의 직접 계산·복사 텐서 결합·순차 소거 모두 Z=10, 행렬 곱 결합 순서의 중간 크기와 연산 횟수 검증. 대표 저해상도 미리보기와 최종 핵심 화면 검수 완료. 결과 기록: `media/computation_structure_06/final/verification.json`.
