# 1장 제작 기준
사용자 확정 대본 23문장·137초. TTS 미제공, 무음.
16:9 1080p30. 기존 computation_structure/layout.py의 ChapterCamera를 재사용한다.
상단 고정 CHAPTER 1 / 장 제목 / 씬 소제목, 구분선. 본문은 .86배·y=-.35 보정. 자막 y=-3.65.
수학: M=diag(3,1), u=(1,1),v=(1,-1). 내적0→2, 각도90→60도.
T=diag(sqrt3,1). 원래 벡터 좌표와 펼쳐 보인 Tu,Tv 좌표를 구별한다.
면적3 변형 w=3^(1-t/2),h=3^(t/2). 모든 중간프레임에서도 일정.
단위원은 고정 방향 d를 d/sqrt(d^TMd)로 정규화. 원래 좌표계에서 표시한다.
일반 SPD는 R diag(3,1) R^T. 실수 공간의 내적 공리, 영벡터 노름0 조건을 포함한다.
Knowledge Atlas inner-product, orthogonality의 성립 조건과 verified 관계를 참조했다.
