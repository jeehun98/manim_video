# Chapter 5 — 계산 복잡도와 P vs NP

사용자 확정 36문장·225초. 16:9 1920×1080·30fps·25개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.

실행: `python longforms/computation_structure/chapter_05/build.py`

대표 씬: `python longforms/computation_structure/chapter_05/build.py --preview --scenes 05,08,12,15,18,20,24`

결과: `exports/computation_structure_05_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. SAT 대입·그래프 인코딩·환원 보존 검증은 verify_math.py. 정의 참고: [Clay 공식 설명](https://www.claymath.org/millennium/p-vs-np/), [Cook–Levin 강의](https://www.andrew.cmu.edu/course/15-251/Lectures/lecture24.pdf). P vs NP 미해결 현황 확인: 2026-12-04.

검증 완료: 225.000초·6,750프레임·1920×1080·30fps·무음. 36문장의 원문과 종료 시각 일치, 자막 범위 및 25씬의 도형 경계 통과, 전체 FFmpeg 디코딩 통과. SAT 진리표와 두 그래프의 각 4,096개 인코딩 대입을 전수 검사. 대표 저해상도 씬과 최종 핵심 화면 검수 완료. 자동 결과: `media/computation_structure_05/final/verification.json`.
