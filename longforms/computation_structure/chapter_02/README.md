# Chapter 2 — 문제의 재표현: 윌슨의 정리와 페르마의 소정리

사용자 확정 19문장·107초. 16:9 1920×1080·30fps·15개 독립 렌더 씬. 음원 미제공으로 무음, 전체 내레이션 자막 포함.

실행: `python longforms/computation_structure/chapter_02/build.py`

대표 씬: `python longforms/computation_structure/chapter_02/build.py --preview --scenes 03,04,06,08,11,14,15`

출력: `exports/computation_structure_02_long.mp4` 및 `.srt`.

앞 두 장과 같은 상단 챕터·장면 소제목·하단 자막 배치. 공통 layout.py, 한글 테마 함수, 기존 씬별 해시 캐시·길이/해상도/fps검증·concat 도구 재사용. 단순 구현의 계산 횟수 비교이며 빠른 팩토리얼 알고리즘의 부재나 하한을 주장하지 않는다.

검수 완료: 대표 씬 저해상도 확인 후 수정, 최종 핵심 화면 확인. 107.000초·3210프레임·1920×1080·30fps·전체 디코딩 및 모든 19문장 자막 범위 검사 통과. 모든 문장 종료 시각은 사용자 제공 값 유지.
