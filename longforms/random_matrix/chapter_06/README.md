# 6장. 난수의 종류를 바꾸어도 반원이 나타날까? — 보편성

확정12문장·80초, 문장 종료6,12,19,27,31,38,47,51,58,67,75,80초. 1920×1080·30fps·2400프레임. 전체 원문 자막, 음원 미제공으로 무음. 각 씬 독립 교체 가능.

실행: `python longforms/random_matrix/chapter_06/prepare.py`, `python longforms/random_matrix/chapter_06/build.py --preview --scene 4`, `python longforms/random_matrix/chapter_06/build.py`. --scene 1부터12까지 선택. 입력·공통 도구·해당 씬 소스·렌더 설정의 해시가 같을 때만 캐시 재사용.

최종 영상 exports/random_matrix_ch06_80s_final.mp4, 별도 자막 같은 이름 .srt. 씬별 영상 media/random_matrix_ch06/final/. 대본 master_script.md, 발음 원고 tts_script.txt, timing.json, manifest.json, scenes.yaml, 씬별 spec.md. 수치 검사 numerical_verification.json, 영상 검사 verification_final.json.

실험: seed42. N(0,1), U(−√3,√3), 동일 확률±1의 모집단 평균0·분산1. 표본을 다시 중심화하거나 표본분산으로 나누지 않는다. 대각 포함 상삼각을 독립 추출하고 대칭 복사, W=A/√n. n100,500,1000 각1회 실제 eigvalsh 결과를 사용한다. 공통 히스토그램 구간 폭0.2·전체 범위[-2.5,2.5], 모든 고유값 포함·면적1 확인. 행렬 색상은 동일한 값에 동일한 색을 쓰며10×10 부분행렬을 표시한다. ±1은 정확히 두 색이다.

E[X⁴]은 정규3·균등9/5·이산1, E[X⁶]은15·27/7·1. 한 연결4회 경로의 구조당 기여 n(n−1)E[X⁴]/n³은0으로 수렴한다. 두 연결을 각2회 쓰는 구조의 기여 n(n−1)(n−2)E[X²]E[Y²]/n³은1로 수렴한다. 전체 m4의 유한 n 합으로 오해하지 않게 표시한다. 현재 세 분포는 모든 고차 모멘트가 존재하며 모든 고정 차수 모멘트·변동 제어가 전역 스펙트럼 극한의 근거다. 평균과 분산만 같으면 임의의 의존 행렬에도 성립한다고 주장하지 않는다.

CLT 비교: 같은 seed 생성기를 이어서 사용, 각 분포·m1,5,30에 대해 독립20000회 정규화한 합. 연속 입력은 실제 히스토그램. 이산 합은 정확한 격자 지점의 경험적 질량을 격자간격으로 나눈 높이의 선과 점으로 표시해 정규밀도와 비교한다. 유한한 이산 합이 연속밀도를 가진다고 표현하지 않는다. 합의 극한과 행렬 스펙트럼 극한은 서로 다른 연산에 대한 비유이다.

출처: [Terence Tao, 254A Notes 4: The semi-circular law](https://terrytao.wordpress.com/2010/02/02/254a-notes-4-the-semi-circular-law/). 사용자 첨부 콘티는 시각 참고로 사용. 마지막은 사용자 확정 질문에 맞춰 분포 고정·관계 변경을 제안하며 실제 대칭성을 제거한 결과는 표시하지 않는다.
