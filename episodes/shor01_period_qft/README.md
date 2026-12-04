# 소인수분해와 양자 푸리에 변환 — 175초 쇼츠

사용자 확정 31문장·175초·18개 독립 Scene. 9:16 1080×1920·30fps·전체 자막 포함 무음. 문장 종료 시각은 timing.json, 사용자 콘티 원문은 storyboard.md에 보존했다. 음성을 별도로 합성하거나 제공된 발화시간을 늘리지 않는다.

실행: `python scripts/render.py shor01` 또는 `python episodes/shor01_period_qft/build.py`

대표 미리보기: `python episodes/shor01_period_qft/build.py --preview --scenes 03,09,11,12,17,18`

출력: `exports/shor01.mp4`, `exports/shor01.srt`. 단일 씬 수정 후 `--scene 11`로 렌더하고 전체 build를 실행하면 동일 입력의 다른 캐시를 재사용한다. 전체 가로판은 추가 제작하지 않았다. 기존 computation_structure/chapter_08/math_data.py의 상태벡터와 quantum_series/shared/theme.py의 한글 텍스트를 재사용한다. 기존 16:9 영상은 잘라내거나 늘리지 않고 세로 레이아웃을 별도로 구현했다.

검사: `python episodes/shor01_period_qft/verify_output.py`. 대본 및 수학 검사만은 `--math-only`. 모든 Scene에서 본문 경계와 자막 경계를 검사한다. 렌더 도구는 각 씬 길이·프레임·해상도를 확인하고 합친 영상 전체를 FFmpeg로 디코딩한다. 무음 상태와 고전적 비교·Q=16 교육 예시의 조건은 brief.md 참조.

검수 완료: 175.000초·5,250프레임·1080×1920·30fps·무음. 확정 31문장과 종료 시각 일치, 18개 씬 배치 검사 및 자막 경계 48회 통과. 대표 6개 씬 애니메이션·가장 긴 네 줄 자막·최종 핵심 6화면과 전체 FFmpeg 디코딩 확인. render_report.json에 소스 해시와 결과 기록.
