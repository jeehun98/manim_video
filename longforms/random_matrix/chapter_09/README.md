# 9장. 무작위 행렬에 규칙적인 정보를 삽입하면 어떻게 될까?

확정11문장·83초·2490프레임. 종료5,12,19,28,33,42,50,58,67,75,83초. 16:9 1920×1080·30fps·전체 원문 자막. 음원 미제공·무음. 전체 영상 기준12:20–13:43.

실행: `python longforms/random_matrix/chapter_09/prepare.py`, `python longforms/random_matrix/chapter_09/build.py --preview --scene 6`, `python longforms/random_matrix/chapter_09/build.py`. --scene 1부터11까지 독립 교체. 입력·공통 도구·해당 씬·설정의 해시가 같을 때만 재사용.

영상 exports/random_matrix_ch09_83s_final.mp4 및 .srt. 씬별 media/random_matrix_ch09/final/. 확정 원고 master_script.md·tts_script.txt, timing.json, manifest.json·scenes.yaml, 각spec.md, numerical_verification.json·verification_final.json.

P=11ᵀ/n=uuᵀ,u=1/√n1. P²=P,Pu=u,rank1, 고유값1과나머지0. 3×3 예시x=(1,4,−2)는Px=(1,1,1)이며 평균1. 2차원 투영 그림은n2인 모형의 실제 직교투영이다.

실험: seed42,n1000. 대각 포함 상삼각을 독립N(0,1)로 뽑고대칭복사,√n으로 나눠W 생성. 같은W와u를 유지하며Mθ=W+θuuᵀ, θ0~4 간격.1인41개에서 전체eigh 계산. 모든고유벡터부호를uᵀv≥0로맞춘다. 행렬원소증가량θ/n, 히트맵은 원소 표준편차1/√n을 단위로 하는 공통 색상 척도로 계산한다. 잡음과 신호 전체를 같은 계수√n으로 표시하며 신호만 임의 증폭하지 않는다. 모든패널은같은θ의데이터를사용한다.

반원 극한의경계2와최대고유값극한2(0≤θ≤1),θ+1/θ(θ>1)을 구분한다. 제곱내적극한은0(θ≤1),1−1/θ²(θ>1). 실제유한n값은정확히극한값과같지않고,θ1이하에서도최대고유값이2를벗어나거나내적이양수일수있다. θ1에서유한행렬의고유값이갑자기불연속적으로이동하는것처럼표현하지않는다. rank1변화는전체경험적분포의극한을변경하지않는다.

2차원 방향 그림은v=αu+√(1−α²)w, α=|uᵀv|인 고차원각도를보존한다. θ마다수직방향w는달라질수있으므로고정평면에서의실제고유벡터궤적은아니다. 방향추정의첫24개성분막대는실제u,v의같은세로축을사용한다. 약한정보에대한결론은현재최고고유쌍분석의점근적한계로제한하고모든검출·추정법의불가능성을주장하지않는다.

검사: 투영고유값·멱등성·벡터예제,41개최고고유쌍잔차(최대약6.4e−15),단위길이·부호·제곱내적·각도. 실제표본은파랑,점근극한·정보방향은골드. 실제최대고유값은주변막대와구분해골드점으로표시한다. 스펙트럼히스토그램은최대값을별도점으로분리해나머지999개를n1000분모로그리므로누락으로재정규화하지않는다.

출처: [Benaych-Georges and Nadakuditi, The eigenvalues and eigenvectors of finite, low rank perturbations of large random matrices](https://arxiv.org/abs/0910.2120). 사용자 첨부콘티는시각참고로사용하며마지막은검출기준·조건으로완결한다. 다음장번호·공분산등새개념은추가하지않는다.
