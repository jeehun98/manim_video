# Chapter 3 — 계산의 재사용

사용자 확정 18문장·112초. 16:9 1920×1080·30fps·16개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 같은 상단 챕터·소제목·하단 자막 배치.

실행: `python longforms/computation_structure/chapter_03/build.py`

대표 씬: `python longforms/computation_structure/chapter_03/build.py --preview --scenes 03,06,09,11,12`

결과: `exports/computation_structure_03_long.mp4`와 `.srt`. `--scene 11`로 병합 장면만 독립 렌더 가능. 공통 layout.py, 한글 테마 함수, 기존 해시 캐시·검증·concat 도구를 재사용한다. 곱셈·덧셈 횟수는 비트 복잡도와 구분한다.

검수: 대표 씬 03·06·09·11·12 저해상도 확인 후 필요한 수정. 최종 핵심 화면 확인. 112.000초·3360프레임·1920×1080·30fps·전체 디코딩, 모든 문장 종료 시각 및 18개 문장 자막 범위 통과. 노드 병합은 같은 항·같은 입력/연산 기준이며, F₁과 F₂는 분리 유지.
