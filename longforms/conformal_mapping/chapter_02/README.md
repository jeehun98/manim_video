# 2장 · 복소미분과 등각사상

사용자 확정 20문장·128초. 11개 독립 씬, 16:9 1920×1080 30fps. 음원 미제공으로 무음·화면 자막·별도 SRT.

실행: `python longforms/conformal_mapping/chapter_02/build.py`
대표 씬: `--preview --scenes 04,05,07,10,11`. 변경 씬: `--scenes 10` 후 인자 없이 재조립.
결과: `exports/conformal_mapping_chapter02_long.mp4` 및 `.srt`.

f(z)=z², z0=1+i. 차분몫 Q(h)=2z0+h를 직접 계산한다.
국소 확대는 [f(z0+rh)-f(z0)]/r=2z0h+rh²를 표시해 실제 관찰 범위를 줄인다.
실선은 실제 변환, 점선은 미분의 선형 근사와 접선이며 접선 사이 60°가 유지된다.
원점에서는 45°인 두 반직선이 90°로 변한다.
±1 근방의 두 대칭 원판은 실제 제곱함수로 완전히 동일한 상을 갖는다.
음의 실수축·원점을 제외한 절단 평면과 오른쪽 반평면 사이의 역변환은 주 제곱근 가지를 사용한다.
화면은 무한한 영역 중 일부만 표시한다. 중간 보간에 전 구간 등각성을 주장하지 않는다.

확정 시간: `timing.json`. 원문: `narration.md`. 발음용: `tts_script.txt`.
화면 표기: `captions.srt`. 장면별 제작 명세: `scenes/01`–`11/spec.md`.
