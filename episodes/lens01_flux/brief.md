# 행렬식이 0에 가까워지면 은하가 밝아진다

[영상](../../exports/lens01.mp4) · [표기 자막](captions.srt) · [발화 시각](timing.json) · [검수 결과](../../media/lens01/verification.json)

원고와 발화는 exports/행렬식 중력렌즈.srt의 35구간을 따르고 exports/행렬식_중력렌즈.mp3를 재생 속도 변경 없이 AAC로 결합한다. 음성 170.900794초, 영상 5127프레임. 소수점 이하의 프레임 경계만 반올림한다.

## 시각화

- 1–10. 얇은 점질량 렌즈 모형에서 광원 위치 β = θ − θ/|θ|². 바깥쪽 상의 지정한 점에 대해 |det J|와 국소 확대율을 함께 추적한다. 광원과 그 상에서 같은 점의 색을 읽는다.
- 11–19. 균일한 표면 밝기의 작은 광원과 한 상을 비교한다. 눈금은 같은 입체각이다. 국소적인 두 방향 배율 2/3, 6을 사용하면 2×2칸은 4/3×12칸으로 늘어난다. 넓이 1인 띠 16개로 다시 나눠 총광량 비 4를 확인한다.
- 20–29. 위 예의 두 주축에 대해 좌표축을 45도 돌려 J = [[5/6,2/3],[2/3,5/6]]으로 나타낸다. 관측 → 광원에서 단위 넓이가 1/4이 된다. 비교용 재배열에서는 두 고유값의 곱을 보존해 평행사변형을 같은 넓이의 정사각형으로 만든다. 역방향 넓이 비는 1 ÷ (1/4) = 4다. 이 국소 예시는 도입과 마지막의 점질량 렌즈와 별개다.
- 30–35. 국소 확대율 10, 100을 비교한 뒤 점질량 모형으로 돌아간다. [허블 M74](https://science.nasa.gov/mission/hubble/science/explore-the-night-sky/hubble-messier-catalog/messier-74/) 사진의 중심부와 가장자리 마스크를 사용했다. ESA/Hubble & NASA, R. Chandar. 사진의 색을 선형 밝기로 환산해 모델의 상대 총광량을 계산한다. 실제 관측 광도 측정값이 아니다. 점별 확대율이 발산하는 임계곡선에서도 유한한 넓이의 은하 전체 광량은 유한하다.

저장소 루트에서 python scripts/render.py lens01 --preview 실행 후 python scripts/render.py lens01 및 python episodes/lens01_flux/verify.py로 렌더와 검수를 진행한다. Manim Camera, Cairo, PyAV, H.264 NVENC, FFmpeg, OpenCV와 기존 longforms/gravitational_lensing/M74.jpg를 사용한다.
