# 제작 기준

확정 대본 166초, 21문장, 21개 독립 씬. 1080×1920 30fps. 음원 미제공으로 무음.

사용자 요청 우선: 메인 시각화(y −0.8~5.5) → 핵심 수식(y −2.05) → 핵심 결과(y −3.65) → 자막(y −5.85). 콘티 마지막 도식의 수식 우선 배치는 채택하지 않는다. 본문 x −3.8~3.4를 중심으로 우측 UI 여백을 확보한다. 자막 실제 경계는 별도 감사한다.

T>0, 자연로그, 0 log 0=0. s=(3,2,1), 기본 T=1. 확률 단체 위 J_s(p)=pᵀs+TH(p), A_T(s)=T log Σ exp(s_i/T). 최적해 p*=Softmax(s/T). KL 방향은 D_KL(p||p*)이며 A_T−J_s=T KL. KL을 공간의 거리로 표시하지 않는다. 곡면은 계산한 J와 H를 사용한다. 높이 차이 곡선은 실제 확률 공간의 선형 단면이다.

함수방정식: 양수·연속·f(0)=1에서 곱셈 코시 방정식; 높은 점수 선호에 α>0. Jaynes는 평균 제약 아래 엔트로피 최대화, μ=2.3을 실제 계산. 볼록 켤레의 정의역은 확률 단체 지시함수 IΔ로 명시. 지수족 미분은 충분통계량 t(X)에 대한 평균과 공분산이다. 강화학습은 이산 행동의 soft Q 최적 정책이며 단순 즉시 보상과 구분한다. 어텐션 점수는 이미 스케일된 예시다.

화면의 베르누이 3개 곡선은 형태 비교를 위해 각 행의 세로 척도가 다르다. 첫 곡선은 A/4, 세 번째는 4A″를 화면에 명시한다.

참조 자료
- Boyd & Vandenberghe, Convex Optimization, §3.3 conjugate functions: https://www.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf
- Stanford CS229T, exponential family log-partition moments: https://web.stanford.edu/class/cs229t/notes.pdf
- Haarnoja et al. (2018), maximum entropy RL: https://proceedings.mlr.press/v80/haarnoja18b.html
- Vaswani et al. (2017), scaled dot-product attention: https://arxiv.org/abs/1706.03762
