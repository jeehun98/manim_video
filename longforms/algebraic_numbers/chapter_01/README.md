# 수의 값을 몰라도 계산할 수 있다?

대수적 수 메인 쇼츠 1편. 사용자 제공 26문장과 종료 시각을 기준으로 172초, 9:16, 1080×1920, 30fps. 음원 미제공으로 무음 영상에 화면 자막을 넣었다.

- [제작 기준](brief.md) · [대본](narration.md) · [발음 원고](tts_script.txt)
- [타이밍](timing.json) · [자막](captions.srt) · [Manim 소스](scene.py)

저장소 루트에서 실행한다. Manim, FFmpeg, FFprobe, LaTeX 및 Malgun Gothic을 사용한다.

~~~powershell
.\.venv\Scripts\python.exe longforms/algebraic_numbers/chapter_01/build.py --preview --scene 3
.\.venv\Scripts\python.exe longforms/algebraic_numbers/chapter_01/build.py
~~~

`--scene 1`부터 `--scene 9`로 해당 장면만 렌더할 수 있다. 전체 빌드는 소스와 설정이 일치하는 장면을 재사용하고, 각 장면의 프레임 수를 확인한 뒤 이어 붙인다. 결과는 `exports/algebraic_numbers_chapter_01_short.mp4`와 동명의 SRT다.
