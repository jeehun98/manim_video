# 8장. 고유값들도 서로 독립적인 난수일까? — 고유값 반발

확정16문장·102초·3060프레임. 종료4,10,17,22,29,38,45,51,55,66,72,78,86,91,97,102초. 16:9 1920×1080·30fps·전체 원문 자막. 음원 미제공·무음. 전체 영상 기준10:38–12:20.

실행: `python longforms/random_matrix/chapter_08/prepare.py`, `python longforms/random_matrix/chapter_08/build.py --preview --scene 7`, `python longforms/random_matrix/chapter_08/build.py`. --scene 1부터16까지 독립 교체. 공통 도구·데이터·타이밍·해당 씬·설정의 해시가 같은 경우에만 캐시 재사용.

영상 exports/random_matrix_ch08_102s_final.mp4, 별도 .srt. 씬별 media/random_matrix_ch08/final/. 확정 원고 master_script.md·tts_script.txt, timing.json, manifest.json·scenes.yaml, 각 씬 spec.md. numerical_verification.json 및 verification_final.json에 계산·영상 검사 기록.

실험 seed42, n300,150회. 독립 반원 표본은 반지름2인 원판의 균등 면적표본을 실수축에 투영해 생성(r=2√U, θ=2πV). 대칭행렬은 대각 포함 상삼각N(0,1)를 독립 추출해 대칭 복사하고√n으로 나눈다. 대각분산1로 앞 장과 같고 유한 n의 엄밀한GOE와는 다르다.

정렬 후 두 끝점이 모두[-1.5,1.5]인 간격만 사용. x=(λi+λi+1)/2, Δ=λi+1−λi, s≈nρsc(x)Δ. 스펙트럼 가장자리에서의 유한 n 효과를 줄인 국소밀도 정규화이며 모든 간격을1로 강제하지 않는다. 간격38428개와38355개, 평균0.9950과0.9990. s<.1 비율9.706% 대0.808%, s<.2 비율18.237% 대3.262%, s<.5 비율39.570% 대18.451%. 전체 분포는45000개씩 집계하며 국소 예시는 첫 시행의 같은 구간을 사용한다.

실제 간격 히스토그램의 분모는 범위0~4를 벗어난 자료도 포함한 전체 간격수. 지수곡선exp(−s)는 독립 표본의 bulk 극한 비교곡선, (π/2)s exp(−πs²/4)는 실수 대칭 모형의 Wigner surmise 근사곡선. 큰 행렬의 정확한 극한 간격 밀도라고 주장하지 않는다.

A=[[a,b],[b,c]]의 정확한 고유값 차이는√((a−c)²+4b²). 독립 Gaussian a,b,c1000개에서 eigvalsh로 확인한다. 행렬 원소를 바꾸면 실제 고유값도 이 공식대로 변한다. u=a−c,v=2b에서 작은 간격은 작은 원판 안에 들어가는 사건이다. 원점주변의 밀도가 매끄럽고양수인 현재 모형에서 한 차 변수의 작은 구간 확률은Θ(ε), 두 차 변수의 원판 확률은Θ(ε²). 도형의 면적비를 실제확률로 표시하지 않는다. 이 모형은 반발 원리를 설명하며 고차원간격분포의완전한증명은 아니다. 반발은 물리적 힘이 아니라 통계적 억제다.

참고: [Henning Schomerus, Random matrix approaches to open quantum systems, Sec.2.1.1](https://www.lancaster.ac.uk/staff/schomeru/publications/schomerus2017random.pdf). 사용자 첨부 콘티는 시각 참고로 사용한다. 마지막은 사용자 확정 질문의 W+θP까지만 제시하고 결과·다음 장번호·엔드카드를 추가하지 않는다.
