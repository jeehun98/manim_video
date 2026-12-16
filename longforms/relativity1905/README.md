# 특수 상대성 이론과 문헌 인용

[완성본](특수상대성.mp4) · [원본 자막](film.srt) · [검사 기록](verification.json)

원본 SRT의 101개 구간과 Downloads/특수상대성.mp3를 사용한다. 대본은 master_script.md, 구간과 씬 경계는 timing.json에 있다. 원문 시각을 보존하며 영상은 30fps 단위로 표시한다. 23번과 67번 뒤의 1ms 공백은 영상에서 앞 자막을 유지한다. 문장 안의 움직임은 연출상 배분한 시간이다.

이 폴더에서 Python 3.12, Manim 0.21, PyAV, Cairo, Pillow, FFmpeg, 맑은 고딕과 Cambria Math를 사용한다. continuous_swap의 Manim Camera와 Cairo 렌더 방식을 재사용했다.

- python plan.py 로 SRT에서 씬 명세와 대본을 추출한다.
- python build.py 로 전체 렌더 및 조립 검사를 수행한다.
- python build.py 5 6 으로 6·7번째 씬을 교체하고 재조립한다. 렌더 인덱스는 0부터 시작한다.
- python finish.py 로 기존 무음 씬을 연결하고 원음 전체를 한 번에 결합해 AAC 경계 지연을 피한다.

논문 표제는 재구성했다. 제3절의 변환식은 현대 기호와 양방향 광선으로 재구성한 유도다. 제6절의 회전 방정식은 진공 SI 표기다. 막대의 고유 길이를 1광초로 두면 v=0.6c에서 외부 길이는 0.8광초이고 왕복은 2초와 0.5초다. 두 행은 각 계에서 왕복 전체를 같은 화면 길이로 정규화했다. 후반의 길이 수축 예시는 별도 10m 막대다.

[1905년 독일어 본문](https://de.wikisource.org/wiki/Zur_Elektrodynamik_bewegter_Körper)
