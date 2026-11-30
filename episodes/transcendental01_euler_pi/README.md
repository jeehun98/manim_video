# Euler 공식과 원주율의 초월성 — 세로 쇼츠

사용자 확정 30문장·173초. 12개 독립 씬, 9:16 1080×1920 30fps. 음원 미제공으로 무음이며 전체 화면 자막과 SRT를 제공한다.

```powershell
py -3.12 episodes/transcendental01_euler_pi/prepare.py
py -3.12 episodes/transcendental01_euler_pi/check.py
py -3.12 episodes/transcendental01_euler_pi/build.py --preview --scene 5
py -3.12 episodes/transcendental01_euler_pi/build.py
```

`--scene N`으로 변경된 씬만 재렌더할 수 있다. 결과 `exports/transcendental01_euler_pi_173s.mp4` 및 `.srt`. 각 씬 소스·관련 문장·공통 소스·설정의 해시가 같을 때만 재사용한다. 최종 영상 길이173초·5190프레임 및 전체 디코딩을 검증한다.

대본의 숫자·영문·수식 표기는 narration.md와 timing.json의 text, 발음 원문은 tts_script.txt와 spoken_text에 보존한다. 시간은 사용자 제공 종료 시각을 그대로 사용한다.

공통 의존성은 `longforms/transcendental_numbers/chapter_04/visuals.py`와 그 안에서 읽는 `timing.json`, `chapter_01/visuals.py`와 `timing.json`. 기존 색·도형·단위원 경로를 재사용하되 9×16 배치를 별도 설계한다. 자막 중심 y=−5.95, 우측 x≤3.5, 실제 하단 −7.1 이상, 본문 하단 −4.5 이상. 이 좌표는 모든 플랫폼의 UI 안전영역을 보장하지 않는다.

수학 내용은 기존 Chapter 4의 검토 결과와 [Milne, Fields and Galois Theory](https://www.jmilne.org/math/CourseNotes/FT461.pdf)를 재사용한다. Hermite–Lindemann 정리 자체는 알려진 정리로 사용한다. α≠0·복소수 범위·가정과 사실 구별·0으로 나누기 제외·대우와 역명제 구별을 표시한다. iπ가 초월수이면 비영 대수적 수 i로 나눈 π도 초월수라는 닫힘 논증을 반영한다.
