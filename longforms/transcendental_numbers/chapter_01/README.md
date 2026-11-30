# 초월수 — 도입과 Chapter 1

사용자 확정 27문장·196초. 도입 0–63초, 본문 63–196초. 16:9 1920×1080, 30fps, 전체 자막. 음원 미제공으로 무음.

15개 독립 씬. 원고와 시각: narration.md, tts_script.txt, timing.json. 씬별 spec.md와 script.txt, 공통 객체 visuals.py. 이번 제공 원고의 도입·마지막 질문을 유지한다.

실행: `py -3.12 longforms/transcendental_numbers/chapter_01/build.py`
대표 검수: 같은 명령에 `--preview --scene 11` 또는 `--preview --scene 13`.

결과: exports/transcendental_numbers_chapter_01_196s.mp4 및 SRT. 도입·본문 MP4 챕터 포함. 변경 시 --scene 번호로 개별 렌더한 뒤 전체 명령으로 재조립한다. 동일 소스 해시·해상도·fps만 재사용한다.

layout_audit.json과 verification_final.json으로 본문·자막 범위, 프레임 수, 해상도, 전체 길이, 문장 종료 시각을 검사한다.

수학적 기준: 유한 차수·유리수 계수·영다항식 제외. 대수적 실수도 조밀하다. 유한 탐색을 π의 초월성 증명으로 사용하지 않는다. x⁵−x−1의 유일 실근은 근호 표현 불가. π 거듭제곱은 Q 위의 선형독립성을 뜻한다. 후속 장의 증명과 영상은 이번 범위에 포함하지 않는다.

참고: [Milne, Fields and Galois Theory](https://www.jmilne.org/math/CourseNotes/FT.pdf), [UCLA Algebra](https://www.math.ucla.edu/~rse/algebra_book.pdf).

자막 표기: caption_text.py의 수식·영문 표기를 timing.json의 text와 SRT에 반영한다. spoken_text와 tts_script.txt는 발음 원문을 보존한다. 자막 변경 시 해당 구간의 씬만 다시 렌더한다.
