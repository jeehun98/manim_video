# 1장 · 공간의 변환과 기하학적 왜곡

인트로 이후 본편 1장. 확정 20문장, 98초. 16:9 1920×1080 30fps, 음원 미제공으로 무음. 화면 자막과 별도 SRT.
기존 60초 인트로는 `../chapter_01/`에 보존한다.

실행: `python longforms/conformal_mapping/chapter_01_geometry/build.py`
대표 씬 확인: `--preview --scenes 04,07,08`.
변경 씬만 렌더: `--scenes 04` 후 인자 없이 실행하면 나머지는 소스 해시로 재사용한다.
결과: `exports/conformal_mapping_chapter01_long.mp4` 및 `.srt`.

`timing.json`: 확정 문장과 타이밍. `narration.md`: 원문. `captions.srt`: 2배·45° 등 화면 표기. `tts_script.txt`: 발음 표기.
장면별 spec은 `scenes/01`–`10/spec.md`, 독립 렌더 클래스는 `scene.py`의 Shot01–Shot10.

수학 설정: F_t(z)=expm1(0.4tz)/(0.4t), F_0(z)=z. F_t'=exp(0.4tz)≠0.
격자 영역 |Re z|,|Im z|≤1.2에서 허수폭은 지수함수의 주기보다 작으므로 단사다.
국소 선형변환 개념도는 정확한 원, 전체 격자의 유한 원은 실제 비선형 상을 사용한다.
확대 장면은 [F(z0+εh)-F(z0)]/ε를 표시한다. ε 감소 시 F'(z0)h로 수렴하며 회전·배율을 유지한다.
