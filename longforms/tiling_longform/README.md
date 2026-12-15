# 행렬 곱셈과 타일링
Windows, Python 3.12, Manim CE 0.21.0, Cairo, Pillow, PyAV, NumPy, FFmpeg. 맑은 고딕과 Cambria Math 사용.
별도 음성 없는 1080p30 영상. script.txt의 각 행은 종료 초와 원문이다. 문장 시간은 정수 초로 변경할 수 있다. design.json은 원래의 애니메이션 좌표이므로 유지한다. 문장 순서와 개수는 고정된다.
 
- python film.py 로 9개 장을 모두 렌더한다. python film.py 0 3 으로 특정 장만 교체한다.
- python finish.py 로 연결, 자막, 미리보기, 전체 디코딩 검사, 소스 압축을 수행한다.
- python -m manim -qh film.py Chapter3 으로 개별 Scene을 재생성할 수도 있다. Chapter0~Chapter8, 전체는 Film이다. 전용 FilmCamera가 Cairo로 각 시각의 행렬과 3차원 좌표를 그린다. 기본 일괄 렌더는 같은 카메라를 직접 PyAV에 연결한다.
- 시간 변경 시 전체를 다시 렌더한다. 긴 자막은 문장 안에서 균등 분할하며 음성 파형을 이용한 정렬은 없다.

## 수학적 가정
고전적 N×N 계산, 스칼라 단위 2계층 메모리, 재계산 없음. T는 N을 나누고 출력 타일은 누적 후 한 번 저장한다. 입력 로드 2N³/T와 출력 포함 2N³/T+N²를 구분한다. 실제 GPU의 DRAM 거래량이나 벤치마크가 아니다. 3T²≤S인 대칭 타일 모델이다. 임의 점 집합의 A, B, C는 각 투영 집합을 가리킨다. 하나의 구간에서 접하는 원소 수는 구간 시작과 끝의 보유량과 읽기 및 쓰기를 포함해 O(S)로 제한된다. 마지막 부분 구간을 제외하고 각 구간의 이동량은 S이다.
 
참고 문헌
- Ballard et al., Minimizing Communication in Linear Algebra https://arxiv.org/abs/0905.2485
- NVIDIA CUDA Best Practices Guide https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html

화면 자막본은 python finish.py 이후 python caption.py 로 생성한다. tiling_ko.mp4는 자막 포함, tiling.mp4는 무자막 원본이다.
