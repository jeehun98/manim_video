# 슈뢰딩거 방정식에서 발견하는 수학적 세계

사용자 제공 최종 대본과 문장 종료 시각을 그대로 적용. 178초, 9:16, 1080×1920, 30fps. TTS 음원 미제공으로 무음. 별도 엔드카드와 다음 편 예고 없음.

11개 독립 씬. 좌상단 전체 개념 지도 상시 고정, 현재 설명하는 노드·연결 강조. 본문은 y≤4, 하단 자막은 중심 y=-6, 문장 단위 26자 줄바꿈. 68–78초와 95–107초의 긴 자막을 대표 검수에 포함.

고유함수 전개는 시간 독립 해밀턴 작용소와 이산 스펙트럼 예시. 에렌페스트 시각화의 정확한 고전 대응은 조화 퍼텐셜의 결맞음 상태에 한정. 역산란은 여러 에너지에서의 산란 정보 및 필요한 결합상태 자료를 전제한다.

KdV 규약은 u_t−6uu_x+u_xxx=0, L=−∂²+u. 수면 높이 η와 퍼텐셜 u의 부호는 u=−η로 구분한다. 실수선에서 충분히 매끄럽고 빠르게 감쇠하는 자료의 역산란 변환을 설명한다. 하이젠베르크 식은 명시적 시간 의존성 없는 관측량. 락스 식과는 교환자 구조의 유사성을 표시하며 두 이론의 동치를 주장하지 않는다.

Atlas CLI는 sources.json 누락으로 실행 불가. concepts.json·relations.json을 직접 검토: inverse-scattering-transform--application--kdv-equation은 proposed이므로 검증된 근거로 취급하지 않았다.

내용 검토 자료: [Cambridge 양자역학 강의](https://www.damtp.cam.ac.uk/user/rrh/notes/pqm13_061113.pdf), [UCLA 고전역학 강의 §9.8](https://pa.ucla.edu/faculty-websites/dhoker-lecture-notes/graduate-courses/mechanics2015.pdf).

렌더: `python episodes/schrodmap01_mathematical_world/build.py`. 대표 미리보기: `python episodes/schrodmap01_mathematical_world/build.py --preview --scene 05 07 10`.
standalone / join은 모두 본문과 178초 길이를 보존하며 별도 종료 카드가 없어 동일한 종료 화면을 사용한다. 요청 범위인 세로형만 제작한다.
