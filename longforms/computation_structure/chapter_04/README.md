# Chapter 4 — 계산 구조의 분해: FFT

사용자 확정 22문장·145초. 16:9 1920×1080·30fps·20개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.

실행: `python longforms/computation_structure/chapter_04/build.py`

대표 씬: `python longforms/computation_structure/chapter_04/build.py --preview --scenes 02,05,09,10,12,16`

결과: `exports/computation_structure_04_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. 수학 검증은 verify_math.py.

검수 완료: 대표 씬 저해상도 동영상 확인, 수정 후 수식·레이아웃 경계 검사, 최종 핵심 화면 확인. 145.000초·4350프레임·1920×1080·30fps·전체 디코딩·22문장 종료 시각 및 자막 범위 통과. DFT/재귀 FFT/단계별 FFT 수치 일치, 음의 부호 규약, 홀짝 분해·대칭성·버터플라이 공유, 비트 반전 순서와 실제 신호 스펙트럼 검증.
