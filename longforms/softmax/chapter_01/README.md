# Softmax · 1장

왜 점수를 확률로 바꿀 때 지수함수를 사용할까?

확정 대본 14문장, 83초, 12개 독립 씬. 16:9 1920×1080 30fps. 전체 내레이션 자막 포함. 음원 미제공으로 무음.

실행: `python longforms/softmax/chapter_01/build.py`
대표 씬: `python longforms/softmax/chapter_01/build.py --preview --scenes 02,05,08,09,11`

출력: `exports/softmax_01_long.mp4`, `exports/softmax_01_long.srt`.

확정 원문과 문장 종료 시각은 narration.md 및 timing.json, 사용자 콘티는 storyboard.md, 씬별 제작 기준은 scenes/ 및 scene.py에 보존.

검증: `python longforms/softmax/chapter_01/verify.py` — 2490프레임·14개 문장 자막·83초 연속성·자막 범위·전체 디코딩 및 SHA-256 기록.
