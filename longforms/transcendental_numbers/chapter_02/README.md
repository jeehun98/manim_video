# Chapter 2 · 대부분의 실수는 왜 초월수일까?

사용자 확정 46문장·268초, 16:9 1920×1080 30fps, 12개 독립 씬. 음원 미제공으로 무음·전체 자막. 자막은 1, 2, ε/2, Cantor 등 수식·영어의 원래 표기를 사용하며 TTS 발음 원문과 분리한다.

실행: `py -3.12 longforms/transcendental_numbers/chapter_02/build.py`
대표 장면 검수: 같은 명령에 `--preview --scene 3`, `--preview --scene 7`, `--preview --scene 10`.
개별 수정은 `--scene 번호`로 렌더한 뒤 전체 명령으로 재조립한다. 관련 소스·해상도·fps가 같은 씬만 해시로 재사용한다.

결과: exports/transcendental_numbers_chapter_02_268s.mp4 및 SRT. 씬 명세·원문은 scenes/NN/spec.md와 script.txt, 화면은 visuals.py, 시간은 timing.json에 있다. 1편의 도형·글꼴·수식·계수 슬롯을 재사용한다.

핵심 조건: 영다항식 제외, 0이 아닌 상수 포함. 각 P_N의 개수는 (2N+1)^(N+1)−1. 새 다항식만 목록에 추가한다. 화면은 실근을 다루며 복소근을 포함해도 가산성은 같다. 소수는 끝에 9가 무한 반복되지 않는 표준 표현, 새 수는 1과 2만 사용한다. I_n의 반지름은 ε/2^(n+1), 길이는 ε/2^n. 구간은 겹칠 수 있으며 합집합의 측도는 길이 합 이하이다. 열거 순서는 대소 순서가 아니다. 대수적 실수와 초월수 모두 조밀하다.

수학적 참고: [MIT · Countable Sets](https://math.mit.edu/~djk/calculus_beginners/chapter01/section04.html), [UC Davis · Measure Theory, Chapter 2](https://math.ucdavis.edu/~hunter/measure_theory/measure_notes_ch2.pdf), [Emory · Cantor’s Diagonal Argument](https://math.oxford.emory.edu/site/math125/cantorsDiagonalArgument/).

이번 사용자 확정 원고의 도입과 마지막 연결 문장을 그대로 유지한다. 1·2편을 합친 추가 영상이나 후속 편은 제작하지 않는다.
