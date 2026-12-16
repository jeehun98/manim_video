# 암기는 어떻게 규칙으로 바뀔까? — 가중치 감쇠
174초, 23개 독립 씬. 1080×1920 30fps. 제공된 확정 문장 종료 시각을 준수한다. 음원 미제공으로 무음.

`py -3.12 episodes/weightdecay01_memory_to_rule/build.py`
`py -3.12 episodes/weightdecay01_memory_to_rule/build.py --preview --scenes 05,13,17,18,21,23`

출력 `exports/weightdecay01.mp4`, 별도 SRT. 계산 자료는 `model.npz`, `math_verification.json`. 수정된 씬만 재렌더하고 조립한다. 긴 문장의 세부 자막 전환은 문장 구간 내 글자 비례로 배치했으며 실제 TTS 정렬값은 아니다.
