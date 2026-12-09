# 공간을 바꾸어 문제를 푸는 수학｜등각사상 — 1장 인트로

사용자 확정 8문장·60초. 16:9, 1920×1080, 30fps. 음원 미제공으로 무음, 화면 자막 및 별도 SRT.
첨부 콘티의 0장 인트로를 요청 번호에 맞춰 1장으로 저장했다.

`python longforms/conformal_mapping/chapter_01/build.py`

변경 씬: `--scenes 06,08`. 대표 저해상도 확인: `--preview --scenes 06,08`.

결과: `exports/conformal_mapping_01_long.mp4`, 동일 이름 `.srt`.

각 독립 씬의 확정 문장과 시간은 `timing.json`, 장면 명세는 `scenes/01`–`08/spec.md`.
공통 원본은 `scene.py`; 실제 sin(z) 영역과 동일 축 배율을 사용한다.
72개 온도 띠의 색상은 원래 y에 고정하고 모든 꼭짓점은 동일한 f_t로 이동한다.
f_t=(1-t)z+t sin(z); Re f_t'(z)=(1-t)+t cos(x)cosh(y)>0 on R.
볼록 영역에서 두 점 사이 선분에 미분을 적분하면 단사성이 따른다.
국소 접선은 cos(z), i cos(z)를 사용한다.
