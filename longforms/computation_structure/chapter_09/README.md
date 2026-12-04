# Chapter 9 — 결국 우리는 무엇을 계산해야 하는가?

확정 10문장·73초·10개 독립 씬. 16:9 1920×1080·30fps·전체 자막 포함 무음. 마지막 질문에서 종료하며 별도 엔드카드 없음.

실행: `python longforms/computation_structure/chapter_09/build.py`

대표 미리보기: `python longforms/computation_structure/chapter_09/build.py --preview --scenes 02,06,09,10`

결과: `exports/computation_structure_09_long.mp4` 및 `.srt`. Chapter0의 자연수 배열 배치·같은 ChapterCamera·한글 테마·기존 해시 캐시와 길이/프레임 검증 도구를 재사용. 상한·하한 그림은 서로 다른 문제와 계산 모형에 대한 연구 방향의 개념도이며 특정 논문의 실제 복잡도 곡선이 아니다. 앞 장에서 확인한 연구 결과를 일반적 관점에서 연결하며 새로운 시사적 결과를 주장하지 않는다.

검수 완료: 최종 73.000초·2,190프레임·1920×1080·30fps·무음. 확정 10문장과 종료 시각 일치, 자막 범위 19회 검사 통과, 10개 씬 배치 검사·대표 전환·최종 핵심 화면 및 전체 스트림 디코딩 확인. `python longforms/computation_structure/chapter_09/verify_output.py`.
