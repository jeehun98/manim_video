# Chapter 3 · 너무 정확하게 근사할 수 있는 수

사용자 확정 31문장·185초, 16:9 1920×1080 30fps, 9개 독립 씬. 음원 미제공으로 무음·전체 자막. 자막은 √2, p/q, qᵈ, Liouville, π, e 등 수식·영문 표기이며 발음 원문은 tts_script.txt와 timing.json의 spoken_text에 보존한다.

실행: `py -3.12 longforms/transcendental_numbers/chapter_03/build.py`
대표 검수: 같은 명령에 `--preview --scene 3`, `--preview --scene 6`, `--preview --scene 8`.
개별 수정은 `--scene 번호`로 렌더한 뒤 전체 명령으로 재조립한다. 도형·글꼴·수식·계수 슬롯은 1편의 공통 함수를 재사용하고, 2편의 타이밍·렌더 방식을 따른다. 관련 소스·자막·해상도·fps 해시가 같은 씬만 재사용한다.

결과: exports/transcendental_numbers_chapter_03_185s.mp4 및 SRT. 씬별 명세와 발음 원고는 scenes/NN/, 공유 화면과 시간 이벤트는 visuals.py, 확정 시각은 timing.json. check.py로 대상 배치와 근사 산술을 검사한다. layout_preflight.json과 verification_final.json에 결과를 기록한다.

수학적 조건: p∈Z, q∈N. 선택한 √2 근사열에서 오차가 감소하며 분모 증가만으로 이를 일반화하지 않는다. E<1일 때 나머지 인수 <4, E≥1도 별도 처리하여 E≥1/(4q²). 일반 정리는 정수 계수 기약다항식·평균값 정리·근방의 |f′| 상한을 사용한다. L의 합은 1!부터 시작. 실제 오차, 첫 나머지 항, 엄밀한 상한을 구분하고 10/9<2를 제시한다. 비순환성을 통해 L의 무리성을 보완한다. 모든 고정된 d와 C>0에 대해 모순을 유도한다. 로그 그래프의 점은 q_n에서 오차의 상한이며 실제 오차가 아니다. 모든 초월수가 Liouville 수의 근사 성질을 갖지는 않는다.

참고: [Cambridge · Topics in Analysis, Theorem 12.7](https://www.dpmms.cam.ac.uk/study/II/TopicsinAnalysis/2023-2024/Topic.pdf), [Freiburg · Elementary Theory of Transcendence](https://home.mathematik.uni-freiburg.de/arithgeom/lehre/ws20/tast.pdf), [Harvey Mudd · Liouville Numbers](https://math.hmc.edu/funfacts/liouville-numbers/).

이번 요청의 확정 도입·마지막 질문을 유지한다. 1–3편 통합본이나 후속 편은 이번 범위에서 생성하지 않는다.
