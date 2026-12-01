# 하나의 수에서 새로운 수의 세계로

대수적 수 메인 쇼츠 2장. 사용자 제공 31문장과 종료 시각을 사용한다. 179초, 독립 장면 12개, 1080×1920, 30fps. 제공 음원이 없어 화면 자막이 있는 무음 영상으로 제작한다.

- [제작 기준](brief.md) · [대본](narration.md) · [발음 원고](tts_script.txt)
- [타이밍](timing.json) · [SRT](captions.srt) · [Manim 소스](scene.py)

저장소 루트에서 실행한다.

~~~powershell
.\.venv\Scripts\python.exe longforms/algebraic_numbers/chapter_02/build.py --preview --scene 3
.\.venv\Scripts\python.exe longforms/algebraic_numbers/chapter_02/build.py --jobs 3
~~~

`--scene 1`부터 `--scene 12`로 각 장면을 독립적으로 렌더한다. 최종 영상과 SRT는 `exports/algebraic_numbers_chapter_02_short.mp4`와 동명의 `.srt`에 저장된다.
