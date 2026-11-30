# 근호, 새로운 수를 만들어 내는 연산

대수적 수 1장의 파생 쇼츠. 사용자 제공 27문장과 종료 시각을 기준으로 170초, 독립 장면 11개, 1080×1920, 30fps. 음원 미제공으로 화면 자막이 있는 무음 영상이다.

- [제작 기준](brief.md) · [대본](narration.md) · [발음 원고](tts_script.txt)
- [타이밍](timing.json) · [자막](captions.srt) · [Manim 소스](scene.py)

저장소 루트에서 Manim, FFmpeg, FFprobe, LaTeX 및 Malgun Gothic을 사용할 수 있는 환경으로 실행한다.

~~~powershell
.\.venv\Scripts\python.exe longforms/algebraic_numbers/radical_short/build.py --preview --scene 8
.\.venv\Scripts\python.exe longforms/algebraic_numbers/radical_short/build.py --jobs 3
~~~

`--scene 1`부터 `--scene 11`로 개별 장면을 확인한다. 전체 빌드는 각 장면과 최종 조립본의 프레임 수를 검증하며, 결과는 `exports/algebraic_numbers_radical_short.mp4`와 동명의 SRT다.
