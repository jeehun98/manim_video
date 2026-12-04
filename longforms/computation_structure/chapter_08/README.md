# Chapter 8 — 양자 계산과 쇼어 알고리즘

사용자 확정 29문장·188초. 16:9 1920×1080·30fps·23개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.

실행: `python longforms/computation_structure/chapter_08/build.py`

대표 씬: `python longforms/computation_structure/chapter_08/build.py --preview --scenes 03,04,10,14,15,16,17,18,20`

결과: `exports/computation_structure_08_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. 위수·GCD·정규화·QFT·부분 측정·간섭 검증은 verify_math.py. 정의·수학 참고: [IBM Shor 알고리즘](https://quantum.cloud.ibm.com/learning/en/courses/fundamentals-of-quantum-algorithms/phase-estimation-and-factoring/shor-algorithm), [IBM 복잡도 분류](https://quantum.cloud.ibm.com/learning/en/courses/quantum-computing-in-practice/applications-of-qc). 확인일 2026-12-04. 예시는 상태벡터의 정확한 수치 시뮬레이션이며 실제 양자 하드웨어 실험이 아니다.

검증 완료: 188.000초·5,640프레임·1920×1080·30fps·무음. 확정 29문장의 원문·종료 시각 일치, 23씬의 본문·제목·자막 경계 및 전체 FFmpeg 디코딩 통과. 위수·GCD·H 간섭·상태 정규화·256개 기저의 가역 오라클·QFT 유니터리성·조건부 및 주변 확률·Q32의 주기/봉우리 간격을 검증. 대표 저해상도 애니메이션과 최종 핵심 화면 검수 완료. Scene 14·15는 114–122초의 한 문장을 나누어 보여주며 중복 발화하지 않는다. 검증 기록: `media/computation_structure_08/final/verification.json`.
