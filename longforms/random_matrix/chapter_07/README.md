# 7장. 난수 사이의 관계를 바꾸면 어떻게 될까? — 원형 법칙과 타원 법칙

사용자 확정11문장·72초. 문장 종료5,10,13,19,28,35,41,50,54,65,72초. 16:9 1920×1080·30fps·2160프레임. 원문 전체 자막, 음원 미제공으로 무음. 전체 영상 기준09:26–10:38.

실행: `python longforms/random_matrix/chapter_07/prepare.py`, `python longforms/random_matrix/chapter_07/build.py --preview --scene 8`, `python longforms/random_matrix/chapter_07/build.py`. --scene 1부터11까지 독립 교체. 입력·공통 도구·해당 씬·설정의 소스 해시가 같을 때만 재사용.

산출물 exports/random_matrix_ch07_72s_final.mp4 및 .srt. 씬별 media/random_matrix_ch07/final/. 확정 대본 master_script.md·tts_script.txt, timing.json, manifest.json·scenes.yaml, 씬별 spec.md, numerical_verification.json·verification_final.json.

실험은 seed42, 모든 원소N(0,1)의 iid 실수 행렬n10,100,1000. W=A/√n의 일반 고유값은 numpy.linalg.eigvals로 계산한다. 비실수 고유값은 켤레쌍이고 실수 고유값도 남는다. 원형 법칙은 원판의 균등 면적밀도1/π이며 반지름의 균등분포가 아니다. 유한 n의 점을 이론 경계 안으로 억지로 옮기지 않는다.

상관 실험은n1000. 독립Gaussian 배열X,Z를 한 번 생성하고 대각과 상삼각을 고정한다. i<j에서 aij=Xij, aji=ρXij+√(1−ρ²)Zij. 대각은Xii. 서로 다른 쌍 및 대각은 독립이다. 모든 주변분포N(0,1)·분산1, 이론 쌍 상관ρ를 유지한다. 표본 상관은정확히ρ가 아니므로 별도 기록. ρ1,.9,.75,.5,.25,0의 실제 스펙트럼을 계산한다. 쌍 결합 산점도320개는 같은X,Z를 사용한 연속 함수로 움직인다. 스펙트럼은 실제 스냅샷 교차 페이드이며 순서가 대응하지 않는 고유값들을 인덱스로 연결하지 않는다. 개별 고유값 궤적은 주장하지 않는다.

0≤ρ<1에서 극한 타원 반축은1+ρ,1−ρ, 면적밀도는1/[π(1−ρ²)]. ρ=0은 단위원판. ρ=1은 퇴화 끝점으로 이차원밀도식에 대입하지 않고 실수축의 반원 분포로 구분한다. 대각 분산은1로 고정하며 GOE의 대각분산2와 혼동하지 않는다. 유한 n의 경계 밖 점이나 실수 고유값 비율을 극한 영역에 반하는 오류로 취급하지 않는다.

Trace와 고유값 합, 켤레쌍, 대칭 끝점의 실수성, 같은 상삼각·대각 유지, 이론 반축 및 표본 상관을 검사한다. 마지막 이웃 간격은ρ1 표본의 실제 정렬된 고유값495~504번째(0기준)를 사용하고, 다음 장 결과·번호·엔드카드는 추가하지 않는다.

수학 근거: [Nguyen and O’Rourke, The Elliptic Law](https://arxiv.org/abs/1208.5883), [Terence Tao, Notes 8: The circular law](https://terrytao.wordpress.com/2010/03/14/254a-notes-8-the-circular-law/). 첨부 콘티는 시각 참고로 사용한다. 대표 변경 장면 저해상도→최종 렌더→프레임·자막·핵심 화면·전체 디코딩 검수.
