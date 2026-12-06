# 상관계수는 사실 각도를 측정하고 있다?

163초 · 1080×1920 · 30fps · 무음 · 전체 자막.

최종: `python scripts/render.py corr01`

대표 씬: `python episodes/corr01_angle/build.py --preview --scene 09`

수치 검증: `python episodes/corr01_angle/prepare.py`

최종 검수: `python episodes/corr01_angle/verify.py`

확정 대본은 narration.md, 문장 종료 시각은 timing.json. tts_script.txt는 발음 원고. 자막 화면 분할은 가독성을 위한 균등 분할이며 원문 종료 시각을 보존. 원 데이터와 회전 검증은 prepare.py·experiments.npz·numerical_verification.json.
