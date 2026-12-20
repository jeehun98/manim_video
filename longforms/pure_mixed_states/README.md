# 양자 상태는 얼마나 순수할까?

21개 독립 장면으로 구성한 1920×1080 30fps 롱폼. exports/순수_혼합.srt의 128개 구간과 같은 이름의 MP3가 기준이다. master_script.md는 녹음 전 원고다. 문장 내부의 애니메이션은 해당 구간에서 보간하며 장면 경계는 가장 가까운 프레임에 맞춘다.

Windows, Manim Community 0.21.0, PyAV, Pillow, NumPy, Cairo, FFmpeg 8, 맑은 고딕 및 Cambria Math가 필요하다. 이 폴더에서 프로젝트 가상환경을 사용한다.

```powershell
$py = "../../.venv/Scripts/python.exe"
& $py prepare.py
& $py render.py (0..20)
& $py assemble.py
```

film.py는 continuous_swap의 Manim 카메라와 Cairo 도형 및 텍스트 함수를 바탕으로 구성했다. 변경한 장면만 렌더하려면 render.py 뒤에 해당 번호만 전달한 뒤 assemble.py를 실행한다. 공통 그리기나 타이밍 변경 시 영향을 받는 장면을 모두 갱신한다. 장면별 final.mp4에는 음성이 포함된다. 전체본은 영상 트랙을 순서대로 연결하고 원본 MP3를 한 번에 인코딩해 장면마다 오디오 패딩이 생기는 것을 피한다.

결과물은 exports/순수_혼합_롱폼.mp4에 저장된다.
