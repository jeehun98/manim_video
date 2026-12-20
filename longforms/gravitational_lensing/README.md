# 중력렌즈의 수학｜반전기하학에서 특이점까지

[음성 결합본](../../exports/gravitational_lensing.mp4) · [화면 표기 자막](../../exports/gravitational_lensing.srt) · [23개 장면](scenes.yaml)

`exports/중력_렌즈.srt`의 192개 발화와 `exports/중력_렌즈.mp3`를 사용했다. 전체 낭독문은 [tts_script.txt](tts_script.txt), 수식 포함 원고는 [master_script.md](master_script.md)다. 원본 SRT는 [captions.srt](captions.srt)에 보존했다. 영상 안의 자막과 배포용 SRT에는 수식과 숫자를 기호로 표기했다.

## 계산과 관측

약한 편향과 얇은 점질량 렌즈를 가정한다. 두 평면의 각좌표는 아인슈타인 각반지름으로 나눈다. 관측 위치 z에서 반전 R(z) = 1 / conjugate(z)를 빼면 광원 위치 F(z)를 얻는다. 원점은 정의역에서 제외한다. 격자에서 λ는 뺄셈을 보여 주는 보간 계수이며 λ = 1에서 렌즈 사상이 된다. 광원 좌표 1.5의 두 상에서 얻은 16배는 국소적인 면적비다.

- [유클리드의 NGC 6505 관측 사진](https://www.esa.int/media/close-up-of-the-einstein-ring-around-galaxy-ngc-6505) · ESA/Euclid/Euclid Consortium/NASA, image processing by J.-C. Cuillandre, G. Anselmi, T. Li. 화면에 맞게 확대하고 일부를 잘랐다. 원문에 CC BY-SA 3.0 IGO 또는 ESA Standard Licence로 명시되어 있다.
- [허블의 M74 사진](https://science.nasa.gov/mission/hubble/science/explore-the-night-sky/hubble-messier-catalog/messier-74/) · ESA/Hubble & NASA, R. Chandar. 중심부를 잘라 가장자리를 부드럽게 처리한 뒤 모형의 광원 B로 사용했다. 관측 화소마다 B(F(z))를 계산했다. 이 실험은 NGC 6505의 실제 질량 분포를 추정하거나 관측 사진을 복원하는 과정과 구별한다.

## 재현

이 폴더에서 PowerShell로 실행한다. 제작 환경은 Windows, Python 3.12.7, Manim 0.21.0의 Camera와 Cairo, PyAV 18.1.0, FFmpeg 9.0.1, NVIDIA NVENC, 맑은 고딕·Cambria·Segoe UI다. NumPy 2.3.3, SciPy 1.16.2, Pillow 11.3.0, pycairo 1.28.0과 Matplotlib 3.11.2, opencv-python-headless 5.1.0.95를 사용했다. 뒤의 두 패키지는 이 환경에서 `media/lens_packages`에 있다.

```powershell
python -X utf8 plan.py
python -X utf8 build.py check 38 47.5 108 138 168 180.35 181 192
python -X utf8 build.py render (1..23)
python -X utf8 assemble.py
python -X utf8 verify.py
```

`check`의 정수부는 발화 번호, 소수부는 해당 발화 안에서의 진행률이다. 예를 들어 `python build.py render 22 23`으로 은하 변형과 이어지는 전환을 다시 만들 수 있다. 장면 시작과 끝은 누적 발화 시각을 가장 가까운 30fps 프레임 경계로 맞춘다.

`media/gravitational_lensing/mux`에는 음성이 들어간 독립 장면을 저장한다. 최종본은 이들의 영상 패킷을 이어 붙이고 원본 MP3 전체를 한 번에 AAC로 인코딩한다. 28,080프레임의 영상은 936초이고 오디오는 936.004초다. `verify.py`는 전체 디코딩과 프레임 시각, 자막 시각, 9개 구간의 음성 상관관계, 반전의 짝과 단위원, 야코비 행렬식, 국소 면적비를 검사한다. [검사 결과](../../media/gravitational_lensing/verification.json) · [주요 화면](../../media/gravitational_lensing/final.jpg)

