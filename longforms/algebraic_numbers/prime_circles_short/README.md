# 소수를 원으로 표현하면 발견할 수 있는 것

대수적 수의 기하학 파생 쇼츠. 173초, 1080×1920, 60fps, 무음·화면 자막.

- [제작 기준](brief.md) · [대본](narration.md) · [발음 원고](tts_script.txt)
- [타이밍](timing.json) · [자막](captions.srt) · [Manim 소스](scene.py)

저장소 루트에서 실행한다.

~~~powershell
.\.venv\Scripts\python.exe longforms/algebraic_numbers/prime_circles_short/build.py --preview --scene 2
.\.venv\Scripts\python.exe longforms/algebraic_numbers/prime_circles_short/build.py --jobs 4
~~~

결과는 `exports/prime_circles_short.mp4`와 동명의 SRT다.
