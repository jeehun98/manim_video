# Chapter 4 · 원주율은 왜 초월수일까?

사용자 요청의 다섯 번째 영상 구간. 첨부 콘티·대본에 따라 Chapter 4로 관리한다. 확정 29문장·170초, 9개 독립 씬, 16:9 1920×1080 30fps. 음원 미제공으로 무음·전체 자막. 화면에는 e, e², e^(iπ), Euler, Hermite–Lindemann 등 수식·영문 표기, TTS에는 발음 원문을 사용한다.

실행: `py -3.12 longforms/transcendental_numbers/chapter_04/build.py`
대표 검수: 같은 명령에 `--preview --scene 4`, `--preview --scene 5`, `--preview --scene 7`.
개별 수정은 --scene 번호로 렌더한 뒤 전체 명령으로 재조립한다. 1편의 도형·글꼴·수식·계수 슬롯을 재사용하며 2·3편의 씬별 시간 이벤트와 해시 캐시를 따른다. 회전은 각도 ValueTracker와 실제 삼각함수 좌표를 연결한다.

결과: exports/transcendental_numbers_chapter_04_170s.mp4 및 SRT. 시간은 timing.json, TTS 원문은 spoken_text와 tts_script.txt, 씬별 명세는 scenes/NN/spec.md. check.py로 프레임 전 대상 배치, 자막, 단위원 좌표, 동일 넓이 축척을 검증한다. 결과는 layout_preflight.json과 verification_final.json.

Hermite–Lindemann 정리는 복소 대수적 α≠0에 대해 적용하는 알려진 정리로 사용한다. 정리 자체의 증명은 생략한다. exp(0)=1은 예외. π의 대수성은 증명을 위한 임시 가정이며, iπ≠0과 대수적 수의 곱셈 닫힘을 명시한다. Euler 공식으로 같은 값이 −1이라는 모순을 얻는다.

작도는 주어진 단위 길이에서 출발하여 눈금 없는 자와 컴퍼스로 유한 번 시행하는 정확 작도이다. 작도 가능 실수는 모두 대수적이지만 역은 거짓. 원과 정사각형은 동일 축척으로 넓이를 맞춘다. √π의 대수성을 가정하면 π의 대수성이 따라 모순이다. 같은 넓이의 정사각형은 존재하며 정확 작도가 불가능한 것이다. 유리수 길이를 이용한 근사 작도는 따로 구분한다.

참고: [Isabelle AFP · Hermite–Lindemann](https://isa-afp.org/browser_info/current/AFP/Hermite_Lindemann/Hermite_Lindemann.html), [Berkeley Math Circle · Construction](https://mathcircle.berkeley.edu/sites/default/files/BMC4/Handouts/construction/construction.html).

사용자 확정 원고의 복습·마지막 질문을 유지한다. 통합본이나 다음 장 영상·음원은 생성하지 않는다.
