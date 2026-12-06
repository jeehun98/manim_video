# 10장. 무작위 행렬을 연구하는 이유

사용자 확정17문장·130초·3900프레임. 종료4,17,26,31,38,48,51,62,69,75,82,88,100,105,111,119,130초. 1920×1080·30fps·전체 원문 자막. 음원 미제공·무음. 전체 영상 기준13:43–15:53.

실행: `python longforms/random_matrix/chapter_10/prepare.py`, `python longforms/random_matrix/chapter_10/build.py --preview --scene 13`, `python longforms/random_matrix/chapter_10/build.py`. --scene 1부터17까지 독립 교체. 입력·공통 도구·해당 씬·설정의 해시가 같을 때만 재사용한다. 영점 계산은 computed_zeros.npy에 캐시한다.

산출물 exports/random_matrix_ch10_130s_final.mp4 및 .srt. 씬별 media/random_matrix_ch10/final/. 대본 master_script.md·tts_script.txt, timing.json, manifest.json·scenes.yaml, 각spec.md, numerical_verification.json·verification_final.json.

## 데이터 분석

설명용 합성 신호·잡음과 실제 수치 계산을 구분한다. 2변수 합성 관측의 표본평균을 제거하고 C=XcXcᵀ/(m−1)을 계산해 PCA 방향·분산을 얻는다. 독립2변수25표본도 모집단공분산I와 달리 서로 다른 표본 고유값을 가진다.

MP 실험은 독립N(0,1), p300변수,m601표본. 각 변수의 표본평균을 제거하고 분모600,γ=p/(m−1)=.5. MP지지구간[(1−√γ)²,(1+√γ)²]≈[.0858,2.9142], 실제잡음최소·최대≈.0915,2.8499. 같은표본에 일방향의모집단분산5를 부여한 표본공분산의 최대값≈5.7562. 여기서는γ<1이라0의원자질량없음. C모형의범위를 위그너반원이나앞장의가산스파이크임계θ1과혼동하지않는다. 경계밖은후보이지모형검토·유의성검증없는신호확정이아니다.

## 물리학

입자 그림은 상호작용 개념도이며 실제 원자핵의 에너지를 계산한 것이 아니다. Hψ=Eψ의 에너지는 Hamiltonian의 고유값. 표시한 준위는 실수대칭 무작위 모형의 실제 고유값(임의 단위)이다. 간격 비교는8장에서 검증한 실수대칭 데이터·같은bulk정규화를재사용한다. GOE곡선은근사이며, 대칭성과동일양자수의준위들을구분해야한다. 모든물리계가같은통계를가진다고주장하지않는다.

## 정수론과 GUE

mpmath.fp.zetazero로1001–6001번째 임계선위영점5001개를직접계산한다. 각root의실수SiegelZ잔차검사·실패시25자리mpmath로재계산하고, 12개는25자리ζ(1/2+iγ)로재확인했다. 최대잔차약1.15e−10. 외부영점표는다운로드하지않았으며이비교에는사용하지않는다. 표본정렬·양의간격확인, 원본double배열SHA256을검사기록에남긴다. 모든비자명영점이임계선에있다는주장은하지않는다.

영점간격은(γk+1−γk)log(mid/(2π))/(2π)로평균밀도를맞춘다. 5000개간격평균≈1.00005. GUE는Z의원소가독립복소표준정규인H=(Z+Z*)/√(2n),n300·100회. H*=H이고실수대칭GOE와다르다. 고유값양끝이[-1.5,1.5]인bulk간격을nρsc(mid)Δ로정규화,25591개평균≈.99887. 실제두히스토그램과GUE위그너추측식(32/π²)s²exp(−4s²/π) 근사곡선을구분한다. 제타영점과에너지준위의일대일대응을주장하지않는다. 제한된결과·수치증거와일반GUE간격추측을구분하고리만가설의증명으로표현하지않는다.

## 근거

- François Chapon, [Introduction to Large Random Matrices, Sec.4](https://www.math.univ-toulouse.fr/~fchapon/files/RMT.pdf).
- Eugene Wigner, [Random Matrices in Physics (1967)](https://www.cpt.univ-mrs.fr/~verga/pdfs/Wigner-1967ve.pdf).
- Andrew Odlyzko, [On the distribution of spacings between zeros of the zeta function (1987)](https://web.williams.edu/Mathematics/sjmiller/public_html/ntprob19/handouts/computational/Odlyzko_DistrSpacingsZerosZeta.pdf).

Knowledge Atlas의zeta-zeros·riemann-zeta-function 및그출처범위를확인해정의와미해결상태를구분했다. 시각참고이미지는참고자료로사용했고새로운승인요청·추가대본으로취급하지않았다. 마지막은극한분포·정보탐색·간격통계를연결해현재확정원문으로완결한다.
