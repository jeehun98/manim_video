# Chapter 7 — 산술 회로와 VP vs VNP

사용자 확정 33문장·213초. 16:9 1920×1080·30fps·24개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.

실행: `python longforms/computation_structure/chapter_07/build.py`

대표 씬: `python longforms/computation_structure/chapter_07/build.py --preview --scenes 03,05,08,11,12,16,19,20,24`

결과: `exports/computation_structure_07_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. 회로 동치·행 연산·순열·VNP 다항식 합 검증은 verify_math.py. 출처 확인: 2026-12-04. [OpenAI 11월23일 원고 안내](https://github.com/openai/math/blob/main/preprints/VP-and-VNP-are-different-November-23-2026/README.md), [Anthropic 공식 자료](https://github.com/anthropics/formal-math/blob/main/vp-vnp/README.md), [VP·VNP 정의](https://github.com/anthropics/formal-math/blob/main/vp-vnp/Statement.lean). 공개 원고의 결과와 교육용 예시를 구분하며 증명 전체를 독립적으로 재검증한 것은 아니다.

Anthropic 원고의 공개일과 범위: [Hexagon v1, 2026-11-23](https://hexagonmath.org/2611.00954v1). 원고별 정량적 하한은 서로 다르므로 영상에서는 특정 하한 식 대신 초다항 규모의 의미를 설명한다. 교육용 회로 크기는 연산 게이트만 세며, 입력과 상수를 포함하는 공식 형식화의 관례와 다항/초다항 구분은 동일하다.

검증 완료: 213.000초·6,390프레임·1920×1080·30fps·무음. 33문장의 원문·종료 시각 일치, 24씬의 본문·제목 경계 및 자막 범위 통과, 전체 FFmpeg 디코딩 통과. 회로 다항식 동치·625개 입력·Gaussian 행 연산·순열 부호·VNP의 기호 합·512개 선택 마스크 검증. 대표 저해상도 애니메이션 및 최종 핵심 화면 검수 완료. 기록: `media/computation_structure_07/final/verification.json`.
