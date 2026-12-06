# 5장. 무작위 값들은 어떻게 서로 상쇄되는가?

사용자 확정 16문장·132초. 종료 시각 7,10,22,25,36,43,49,56,64,73,85,95,103,112,122,132초. 16:9 1920×1080, 30fps, 전체 원문 자막. 음원 미제공으로 무음.

실행: `python longforms/random_matrix/chapter_05/prepare.py`, `python longforms/random_matrix/chapter_05/build.py --preview --scene 12`, `python longforms/random_matrix/chapter_05/build.py`. --scene 1부터16까지 독립 교체 가능. 해시가 같은 입력의 렌더만 재사용한다.

산출물은 exports/random_matrix_ch05_132s_final.mp4 및 .srt. 씬별 영상은 media/random_matrix_ch05/final/. 확정 원고 master_script.md·tts_script.txt, 타이밍 timing.json, 씬 목록 manifest.json·scenes.yaml, 검사 numerical_verification.json·verification_final.json.

대각 및 상삼각을 독립 N(0,1)로 뽑아 대칭 복사한다. 무방향 연결은 하나의 확률변수이고 대각 원소는 고리다. W=A/√n. 기댓값0은 개별 항이0이라는 뜻이 아니다. 두 점 반복 경로는 E[X⁴]=3이나 구조당 배치 수가 n(n−1)이며, 세 점 경로의 각 구조는 n(n−1)(n−2)개이고 기댓값1. 전체 합을 n³으로 나누면 두 지배 구조가 각각1에 수렴한다. 제시한 경로별 기여는 전체 유한 n 합과 구분한다. 모든 고리·반복을 포함한 작은 n의 완전 열거는 E[m₄(W)]=2+1/n을 확인한다.

새 연결 이동과 복귀의 Dyck 경로를 자동 생성해2,5,14개를 확인한다. 반원 밀도의0~8차 모멘트를 수치 적분으로 검증한다. 유한한 몇 차수만의 일치를 분포 수렴의 증명으로 삼지 않는다. 모든 고정 차수의 모멘트 수렴과 변동 제어가 근거다.

독립 곱·제곱은 seed42,10000회. 행렬 m₄ 실험은 seed2026, n=10,30,100,300 각각100회. Tr(W⁴)=sum((W@W)²)를 사용하며 고유값 계산은 필요하지 않다. 오차 구간은100개 값의 평균±표준편차(ddof=0), 신뢰구간이 아니다. 표본 평균을 이론값2로 강제하지 않는다.

수학 근거: [Terence Tao, 254A Notes 4: The semi-circular law](https://terrytao.wordpress.com/2010/02/02/254a-notes-4-the-semi-circular-law/). 사용자 첨부 콘티는 시각 참고로 사용하며 다음 장 예고는 넣지 않는다. 공통 폰트·수식·색상·자막 및 해시 기반 빌드 도구는 앞 장을 재사용한다.
