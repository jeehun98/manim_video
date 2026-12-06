# 표본분산은 왜 n−1로 나눌까?

177초 · 1080×1920 · 30fps · 무음 · 전체 자막.

최종: `python scripts/render.py variance01`

대표 씬: `python episodes/variance01_lost_dimension/build.py --preview --scene 06`

사영과 에너지 검증: `python episodes/variance01_lost_dimension/prepare.py`

최종 검수: `python episodes/variance01_lost_dimension/verify.py`

확정 대본은 narration.md, 종료 시각은 timing.json, TTS 원고는 tts_script.txt. 긴 문장의 자막 화면 분할은 가독성을 위한 균등 분할이며, 원래 문장 종료 시각을 보존. actual 3D 좌표를 하나의 직교 카메라로 화면 투영하는 가벼운 Manim 객체를 사용. 기하학적 항등식과 분포별 기댓값 수치 검증은 numerical_verification.json.
